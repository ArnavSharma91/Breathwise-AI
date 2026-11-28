"""Schemas for Environmental Impact Tracker and User Actions."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import PaginationMeta, StrictBaseModel

ActionType = Literal[
    "carpooling",
    "public_transit",
    "cycling",
    "walking",
    "energy_saving",
]


class ImpactCalculationRequest(StrictBaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    action_type: ActionType
    distance_km: float = Field(default=0.0, ge=0, le=500)
    passengers_shared: int = Field(default=2, ge=2, le=8)
    kwh_saved: float = Field(default=0.0, ge=0, le=200)
    baseline_vehicle: Literal["petrol_car", "diesel_car", "two_wheeler"] = "petrol_car"
    notes: str | None = Field(default=None, max_length=250)


class ImpactAssumptions(BaseModel):
    baseline_emission_factor_kg_per_km: float
    action_emission_factor_kg_per_km: float
    grid_emission_factor_kg_per_kwh: float
    fuel_efficiency_km_per_liter: float
    passengers_shared: int | None = None
    comparison_basis: str
    estimation_disclaimer: str


class ImpactCalculationResponse(BaseModel):
    action_type: ActionType
    distance_km: float
    kwh_saved: float
    estimated_co2_saved_kg: float = Field(ge=0)
    estimated_fuel_saved_liters: float = Field(ge=0)
    vehicle_distance_avoided_km: float = Field(ge=0)
    assumptions: ImpactAssumptions
    is_estimate: bool = True


class UserActionCreate(ImpactCalculationRequest):
    pass


class UserActionRecord(BaseModel):
    action_id: str
    user_id: str
    action_type: ActionType
    distance_km: float
    kwh_saved: float = 0.0
    estimated_co2_saved_kg: float
    estimated_fuel_saved_liters: float
    vehicle_distance_avoided_km: float
    assumptions: ImpactAssumptions
    notes: str | None = None
    created_at: datetime


class ImpactPeriodSummary(BaseModel):
    actions_completed: int = Field(ge=0)
    estimated_co2_saved_kg: float = Field(ge=0)
    estimated_fuel_saved_liters: float = Field(ge=0)
    vehicle_distance_avoided_km: float = Field(ge=0)


class HistoryResponse(BaseModel):
    user_id: str
    weekly_summary: ImpactPeriodSummary
    monthly_summary: ImpactPeriodSummary
    all_time_summary: ImpactPeriodSummary
    actions: list[UserActionRecord]
    plans: list[dict[str, object]]
    chats: list[dict[str, object]]
    pagination: PaginationMeta
    estimation_disclaimer: str
