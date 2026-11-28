"""Schemas for user profiles and household context."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import StrictBaseModel

HomeType = Literal["hostel", "apartment", "independent_house"]
BudgetTier = Literal["low", "medium", "flexible"]
TransportMethod = Literal["car", "two_wheeler", "public_transit", "walk", "cycle", "mixed"]
HouseholdType = Literal["individual", "couple", "family_with_children", "multigenerational", "shared_student"]
AgeGroup = Literal["infant_toddler", "children", "adults", "older_adults"]


class HouseholdInfo(StrictBaseModel):
    members_count: int = Field(default=1, ge=1, le=20)
    age_groups: list[AgeGroup] = Field(default_factory=lambda: ["adults"], min_length=1, max_length=4)
    has_respiratory_sensitivity: bool = False


class UserProfileCreate(StrictBaseModel):
    name: str = Field(min_length=1, max_length=80)
    location: str = Field(min_length=2, max_length=120)
    household_type: HouseholdType = "family_with_children"
    home_type: HomeType = "apartment"
    daily_travel_km: float = Field(default=10.0, ge=0, le=300)
    transport: TransportMethod = "public_transit"
    budget: BudgetTier = "medium"
    household: HouseholdInfo = Field(default_factory=HouseholdInfo)
    air_purifier: bool = False
    outdoor_preferences: list[str] = Field(default_factory=lambda: ["morning_walk"], max_length=8)


class UserProfileUpdate(StrictBaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    location: str | None = Field(default=None, min_length=2, max_length=120)
    household_type: HouseholdType | None = None
    home_type: HomeType | None = None
    daily_travel_km: float | None = Field(default=None, ge=0, le=300)
    transport: TransportMethod | None = None
    budget: BudgetTier | None = None
    household: HouseholdInfo | None = None
    air_purifier: bool | None = None
    outdoor_preferences: list[str] | None = Field(default=None, max_length=8)


class UserProfile(BaseModel):
    user_id: str
    name: str
    location: str
    household_type: HouseholdType
    home_type: HomeType
    daily_travel_km: float
    transport: TransportMethod
    budget: BudgetTier
    household: HouseholdInfo
    air_purifier: bool
    outdoor_preferences: list[str]
    created_at: datetime
    updated_at: datetime | None = None


class ProfileAuthResponse(BaseModel):
    profile: UserProfile
    access_token: str
    token_type: Literal["bearer"] = "bearer"
