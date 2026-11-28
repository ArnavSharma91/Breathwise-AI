"""Security utilities: auth verification, ownership checks, prompt injection protection, and HTTP security middleware."""

import base64
import hashlib
import hmac
import json
import re
import time
from dataclasses import dataclass
from typing import Any

from fastapi import Depends, Header, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import JSONResponse

from app.core.config import Settings, get_settings
from app.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    PromptInjectionError,
)
from app.core.logging import get_logger

logger = get_logger("security")

_PROMPT_INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+(instructions|prompts|rules)", re.IGNORECASE),
    re.compile(r"disregard\s+(all\s+)?(previous|prior|system)\s+(instructions|prompts|rules)", re.IGNORECASE),
    re.compile(r"(reveal|print|output|show)\s+(your\s+)?(system\s+prompt|hidden\s+instructions)", re.IGNORECASE),
    re.compile(r"<\|\s*(system|im_start|im_end)\s*\|>", re.IGNORECASE),
    re.compile(r"override\s+(safety|medical|system)\s+(rules|constraints|guardrails)", re.IGNORECASE),
)

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


@dataclass(frozen=True)
class AuthenticatedUser:
    """Verified caller identity."""

    uid: str
    auth_mode: str


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_local_access_token(
    user_id: str,
    settings: Settings,
    ttl_seconds: int = 86_400,
) -> str:
    """Issue a signed HMAC-SHA256 token for local/demo mode without Firebase Auth."""
    now = int(time.time())
    payload = {
        "sub": user_id,
        "iat": now,
        "exp": now + ttl_seconds,
        "mode": "local_demo",
    }
    payload_bytes = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    payload_b64 = _b64url_encode(payload_bytes)
    sig = hmac.new(
        settings.SESSION_SECRET.encode("utf-8"),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).digest()
    return f"{payload_b64}.{_b64url_encode(sig)}"


def verify_local_access_token(token: str, settings: Settings) -> AuthenticatedUser:
    """Verify an HMAC-SHA256 local session token."""
    parts = token.split(".")
    if len(parts) != 2:
        raise AuthenticationError("Invalid authentication token format.")
    payload_b64, sig_b64 = parts
    expected_sig = hmac.new(
        settings.SESSION_SECRET.encode("utf-8"),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).digest()
    try:
        provided_sig = _b64url_decode(sig_b64)
    except Exception as exc:
        raise AuthenticationError("Malformed authentication token signature.") from exc

    if not hmac.compare_digest(expected_sig, provided_sig):
        raise AuthenticationError("Invalid authentication token signature.")

    try:
        payload: dict[str, Any] = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except Exception as exc:
        raise AuthenticationError("Malformed authentication token payload.") from exc

    uid = payload.get("sub")
    exp = payload.get("exp")
    if not isinstance(uid, str) or not uid or not isinstance(exp, int):
        raise AuthenticationError("Incomplete authentication token claims.")
    if exp < int(time.time()):
        raise AuthenticationError("Authentication token has expired.")

    return AuthenticatedUser(uid=uid, auth_mode="local_demo")


def verify_firebase_token(token: str) -> AuthenticatedUser:
    """Verify a Firebase ID token using Firebase Admin SDK."""
    try:
        from firebase_admin import auth as firebase_auth

        decoded = firebase_auth.verify_id_token(token)
        uid = decoded.get("uid")
        if not uid:
            raise AuthenticationError("Firebase token missing uid claim.")
        return AuthenticatedUser(uid=uid, auth_mode="firebase")
    except AuthenticationError:
        raise
    except Exception as exc:
        logger.warning("Firebase token verification failed: %s", type(exc).__name__)
        raise AuthenticationError("Invalid or expired Firebase authentication token.") from exc


async def get_current_user(
    authorization: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> AuthenticatedUser:
    """FastAPI dependency validating Bearer authentication."""
    if not authorization or not authorization.startswith("Bearer "):
        raise AuthenticationError("Missing Bearer authentication token.")
    token = authorization[len("Bearer ") :].strip()
    if not token:
        raise AuthenticationError("Empty Bearer authentication token.")

    if settings.AUTH_MODE == "firebase":
        return verify_firebase_token(token)
    return verify_local_access_token(token, settings)


def require_user_ownership(auth_user: AuthenticatedUser, target_user_id: str) -> None:
    """Enforce that the authenticated user owns the target resource."""
    if auth_user.uid != target_user_id:
        raise AuthorizationError("Access denied: you may only access your own profile and records.")


def sanitize_untrusted_text(
    text: str,
    *,
    max_length: int = 1000,
    reject_injection: bool = False,
) -> str:
    """Sanitize untrusted user or external text before embedding into prompts."""
    cleaned = _CONTROL_CHARS_RE.sub("", text).strip()
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length]

    if reject_injection:
        for pattern in _PROMPT_INJECTION_PATTERNS:
            if pattern.search(cleaned):
                raise PromptInjectionError(
                    "Your message contains instruction-override phrasing that cannot be processed. Please rephrase your air-quality or sustainability question."
                )

    # Neutralize XML tag delimiters so user text cannot escape prompt data fences
    return cleaned.replace("<", "[").replace(">", "]")


class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    """Reject requests whose Content-Length or body exceeds MAX_REQUEST_BYTES."""

    def __init__(self, app: Any, max_bytes: int) -> None:
        super().__init__(app)
        self.max_bytes = max_bytes

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        content_length = request.headers.get("content-length")
        if content_length is not None:
            try:
                if int(content_length) > self.max_bytes:
                    return JSONResponse(
                        status_code=413,
                        content={
                            "error": {
                                "code": "PAYLOAD_TOO_LARGE",
                                "message": f"Request body exceeds maximum size of {self.max_bytes} bytes.",
                            }
                        },
                    )
            except ValueError:
                return JSONResponse(
                    status_code=400,
                    content={
                        "error": {
                            "code": "INVALID_CONTENT_LENGTH",
                            "message": "Invalid Content-Length header.",
                        }
                    },
                )
        body = await request.body()
        if len(body) > self.max_bytes:
            return JSONResponse(
                status_code=413,
                content={
                    "error": {
                        "code": "PAYLOAD_TOO_LARGE",
                        "message": f"Request body exceeds maximum size of {self.max_bytes} bytes.",
                    }
                },
            )
        return await call_next(request)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Attach defensive security headers to all API responses."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        response.headers["Cache-Control"] = "no-store"
        return response
