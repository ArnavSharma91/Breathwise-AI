"""Schemas for environmental measurements, weather, and AQI calculation."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


AQIStandard = Literal["CPCB_NAQI", "US_EPA"]
AQICategory = Literal[
    "Good",
    "Satisfactory",
    "Moderate",
    "Poor",
    "Very Poor",
    "Severe",
    "Moderate (US EPA)",
    "Unhealthy for Sensitive Groups",
    "Unhealthy",
    "Very Unhealthy",
    "Hazardous",
    "Unavailable",
]


class PollutantReading(BaseModel):
    parameter: Literal["pm25", "pm10", "no2", "so2", "co", "o3", "nh3"]
    display_name: str
    value: float = Field(ge=0)
    unit: str
    normalized_value: float = Field(ge=0)
    normalized_unit: str
    sub_index: int | None = Field(default=None, ge=0, le=500)
    measured_at: datetime | None = None


class WeatherCondition(BaseModel):
    temperature_c: float | None = None
    humidity_percent: float | None = Field(default=None, ge=0, le=100)
    wind_speed_kmh: float | None = Field(default=None, ge=0)
    condition: str = "Unavailable"
    source: str = "Unavailable"
    observed_at: datetime | None = None


class AQIResponse(BaseModel):
    location_query: str
    resolved_location: str
    country_code: str | None = None
    latitude: float | None = None
    longitude: float | None = None

    aqi_calculable: bool
    aqi_value: int | None = Field(default=None, ge=0, le=500)
    aqi_category: str
    severity_level: Literal["low", "moderate", "high", "very_high", "severe", "unavailable"]
    applicable_standard: AQIStandard
    dominant_pollutant: str | None = None
    aqi_unavailable_reason: str | None = None

    pm25_ug_m3: float | None = Field(default=None, ge=0)
    pm10_ug_m3: float | None = Field(default=None, ge=0)
    pollutants: list[PollutantReading] = Field(default_factory=list)
    weather: WeatherCondition

    data_source: str
    station_name: str | None = None
    last_updated: datetime | None = None
    freshness_status: Literal["fresh", "aging", "stale", "unavailable", "demonstration"]
    freshness_minutes: int | None = Field(default=None, ge=0)
    is_demo: bool = False
    precautions: list[str] = Field(default_factory=list)
    methodology_note: str
