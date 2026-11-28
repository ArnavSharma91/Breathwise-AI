"""Schemas for Personalized AI Daily Planner and Indoor/Sustainable Recommendations."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import StrictBaseModel

PriorityLevel = Literal["critical", "high", "medium", "low"]


class RecommendationItem(BaseModel):
    action: str = Field(min_length=3, max_length=200)
    reason: str = Field(min_length=5, max_length=400)
    priority: PriorityLevel
    expected_personal_benefit: str = Field(min_length=5, max_length=300)
    environmental_impact: str = Field(min_length=5, max_length=300)
    practical_instructions: list[str] = Field(min_length=1, max_length=5)


class SustainableAlternative(BaseModel):
    category: Literal[
        "individual_vehicle",
        "short_distance_trip",
        "waste_burning",
        "energy_appliance",
        "disposable_products",
    ]
    current_habit: str
    recommended_alternative: str
    affordability_note: str
    local_feasibility: str
    estimated_benefit: str


class IndoorTip(BaseModel):
    topic: Literal[
        "dust_control",
        "hepa_purifier",
        "ventilation_timing",
        "smoke_free",
        "combustion_reduction",
        "wet_mopping",
        "low_cost_improvement",
    ]
    title: str
    guidance: str
    distinction_note: str
    budget_tier_fit: Literal["all", "low", "medium", "flexible"]


class DailyPlanContent(BaseModel):
    """Structured JSON output schema expected from Gemini or deterministic fallback."""

    summary: str = Field(min_length=10, max_length=500)
    morning_recommendations: list[RecommendationItem] = Field(min_length=1, max_length=4)
    afternoon_recommendations: list[RecommendationItem] = Field(min_length=1, max_length=4)
    evening_recommendations: list[RecommendationItem] = Field(min_length=1, max_length=4)
    outdoor_activity_guidance: list[RecommendationItem] = Field(min_length=1, max_length=3)
    transportation_alternatives: list[RecommendationItem] = Field(min_length=1, max_length=3)
    indoor_air_quality_precautions: list[RecommendationItem] = Field(min_length=1, max_length=4)
    budget_friendly_suggestions: list[RecommendationItem] = Field(min_length=1, max_length=3)
    indoor_tips: list[IndoorTip] = Field(min_length=3, max_length=7)
    sustainable_alternatives: list[SustainableAlternative] = Field(min_length=3, max_length=5)


class DailyPlanRequest(StrictBaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    location: str | None = Field(default=None, min_length=2, max_length=120)
    demo: bool = False


class DailyPlanResponse(BaseModel):
    plan_id: str
    user_id: str
    date: str
    environmental_context: dict[str, object]
    plan: DailyPlanContent
    ai_mode: Literal["gemini_live", "demo_rule_based", "deterministic_fallback"]
    model_used: str
    disclaimer: str
    created_at: datetime
