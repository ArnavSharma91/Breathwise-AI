"""Schemas for Community Clean-Air Challenges and Neighborhood Initiatives."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import StrictBaseModel


class CommunityChallenge(BaseModel):
    challenge_id: str
    title: str
    description: str
    category: Literal["carpool", "clean_commute", "zero_burning", "energy_conservation", "neighborhood_campaign"]
    neighborhood: str
    start_date: str
    end_date: str
    participation_count: int = Field(ge=0)
    target_participants: int = Field(ge=1)
    status: Literal["active", "upcoming", "completed"]
    collective_estimated_co2_saved_kg: float = Field(ge=0)


class CarpoolInitiative(BaseModel):
    initiative_id: str
    corridor: str
    schedule: str
    active_members_count: int = Field(ge=1)
    coordinator_alias: str
    status: Literal["open", "full"]


class CommunityStats(BaseModel):
    total_active_challenges: int
    total_participations: int
    collective_actions_logged: int
    collective_estimated_co2_saved_kg: float
    privacy_note: str


class CommunityResponse(BaseModel):
    challenges: list[CommunityChallenge]
    carpool_initiatives: list[CarpoolInitiative]
    stats: CommunityStats
    updated_at: datetime


class ChallengeJoinRequest(StrictBaseModel):
    challenge_id: str = Field(min_length=1, max_length=100)
