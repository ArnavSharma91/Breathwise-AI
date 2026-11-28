"""Schemas for the GenAI Conversational Assistant."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import StrictBaseModel


class ChatRequest(StrictBaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    question: str = Field(min_length=2, max_length=1000)
    location: str | None = Field(default=None, min_length=2, max_length=120)
    conversation_id: str | None = Field(default=None, max_length=100)
    demo: bool = False


class ChatStructuredOutput(BaseModel):
    answer: str = Field(min_length=10, max_length=2500)
    verified_live_facts_used: list[str] = Field(default_factory=list, max_length=8)
    general_guidance_notes: list[str] = Field(default_factory=list, max_length=6)
    actionable_steps: list[str] = Field(default_factory=list, max_length=6)
    urgent_medical_escalation: bool = False
    medical_escalation_message: str | None = None


class ChatResponse(BaseModel):
    conversation_id: str
    user_id: str
    question: str
    answer: str
    verified_live_facts_used: list[str]
    general_guidance_notes: list[str]
    actionable_steps: list[str]
    urgent_medical_escalation: bool
    medical_escalation_message: str | None = None
    ai_mode: Literal["gemini_live", "demo_rule_based", "deterministic_fallback"]
    environmental_snapshot_summary: str
    disclaimer: str
    created_at: datetime


class ChatHistoryItem(BaseModel):
    conversation_id: str
    user_id: str
    question: str
    answer: str
    created_at: datetime
