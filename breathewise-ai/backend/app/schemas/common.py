"""Shared Pydantic schema helpers and response envelopes."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictBaseModel(BaseModel):
    """Base schema disallowing unexpected extra fields for strict input validation."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class HealthResponse(BaseModel):
    status: Literal["healthy", "degraded"]
    service: str
    version: str
    repository_mode: str
    auth_mode: str
    gemini_configured: bool
    demo_mode_default: bool
    timestamp: datetime


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] | None = None


class ErrorResponse(BaseModel):
    error: ErrorBody


class PaginationMeta(BaseModel):
    total: int = Field(ge=0)
    limit: int = Field(ge=1)
    offset: int = Field(ge=0)
    has_more: bool
