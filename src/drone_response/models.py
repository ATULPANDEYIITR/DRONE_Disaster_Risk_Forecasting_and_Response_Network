"""Validated request and response models for the decision-support API."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Identifier = Annotated[
    str, Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
]
Coordinate = Annotated[float, Field(ge=-90, le=90)]
Longitude = Annotated[float, Field(ge=-180, le=180)]


class StrictModel(BaseModel):
    """Reject unknown fields rather than silently accepting misspelled inputs."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class HazardType(StrEnum):
    FLOOD = "flood"
    WILDFIRE = "wildfire"
    EARTHQUAKE = "earthquake"
    CYCLONE = "cyclone"
    LANDSLIDE = "landslide"
    INDUSTRIAL = "industrial"
    OTHER = "other"


class RiskLevel(StrEnum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    VERY_HIGH = "very_high"
    CRITICAL = "critical"


class DroneStatus(StrEnum):
    AVAILABLE = "available"
    ASSIGNED = "assigned"
    MAINTENANCE = "maintenance"
    OFFLINE = "offline"


class HazardObservation(StrictModel):
    """User-supplied hazard indicators; values are not fetched from live sensors."""

    hazard_id: Identifier
    hazard_type: HazardType
    latitude: Coordinate
    longitude: Longitude
    severity: float = Field(ge=0, le=10, description="Assessed hazard intensity on a 0-10 scale")
    exposure: float = Field(ge=0, le=10, description="People/assets exposed on a 0-10 scale")
    vulnerability: float = Field(ge=0, le=10, description="Local vulnerability on a 0-10 scale")
    trend_per_24h: float = Field(
        default=0,
        ge=-10,
        le=10,
        description="Expected change in severity points per 24 hours, from -10 to +10",
    )
    data_confidence: float = Field(default=0.75, ge=0, le=1)
    forecast_hours: int = Field(default=24, ge=1, le=72)
    observed_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @field_validator("observed_at")
    @classmethod
    def require_timezone_aware_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("observed_at must include a timezone, for example +00:00 or Z")
        return value


class ForecastResult(StrictModel):
    hazard_id: Identifier
    hazard_type: HazardType
    latitude: Coordinate
    longitude: Longitude
    baseline_score: float = Field(ge=0, le=100)
    risk_score: float = Field(ge=0, le=100)
    risk_level: RiskLevel
    expected_change: float
    forecast_hours: int
    data_confidence: float = Field(ge=0, le=1)
    observed_at: datetime
    model_version: str = "transparent-weighted-baseline-v1"
    advisories: list[str] = Field(default_factory=list)


class Drone(StrictModel):
    drone_id: Identifier
    latitude: Coordinate
    longitude: Longitude
    battery_percent: float = Field(ge=0, le=100)
    max_flight_distance_km: float = Field(
        gt=0, le=1000, description="Total mission distance at 100% battery"
    )
    payload_capacity_kg: float = Field(ge=0, le=500)
    cruise_speed_kph: float = Field(default=45, gt=0, le=300)
    max_wind_speed_kph: float = Field(default=35, ge=0, le=250)
    status: DroneStatus = DroneStatus.AVAILABLE


class ResponseTask(StrictModel):
    task_id: Identifier
    hazard_id: Identifier
    latitude: Coordinate
    longitude: Longitude
    risk_score: float = Field(ge=0, le=100)
    people_at_risk: int = Field(default=0, ge=0, le=10_000_000)
    requested_payload_kg: float = Field(default=0, ge=0, le=500)
    wind_speed_kph: float = Field(default=0, ge=0, le=250)


class ResponsePlanRequest(StrictModel):
    tasks: list[ResponseTask] = Field(min_length=1, max_length=100)
    drones: list[Drone] = Field(min_length=1, max_length=100)
    reserve_battery_percent: float = Field(default=25, ge=10, le=50)

    @model_validator(mode="after")
    def require_unique_identifiers(self) -> ResponsePlanRequest:
        task_ids = [task.task_id for task in self.tasks]
        drone_ids = [drone.drone_id for drone in self.drones]
        if len(task_ids) != len(set(task_ids)):
            raise ValueError("task_id values must be unique within a request")
        if len(drone_ids) != len(set(drone_ids)):
            raise ValueError("drone_id values must be unique within a request")
        return self


class DroneAssignment(StrictModel):
    task_id: Identifier
    hazard_id: Identifier
    drone_id: Identifier
    one_way_distance_km: float = Field(ge=0)
    round_trip_distance_km: float = Field(ge=0)
    estimated_round_trip_minutes: float = Field(ge=0)
    estimated_battery_used_percent: float = Field(ge=0)
    projected_landing_battery_percent: float = Field(ge=0, le=100)


class UnassignedTask(StrictModel):
    task_id: Identifier
    reason: str


class ResponsePlanResult(StrictModel):
    assignments: list[DroneAssignment]
    unassigned: list[UnassignedTask]
    total_tasks: int
    assigned_tasks: int
    unassigned_tasks: int
    reserve_battery_percent: float
    operational_note: str = (
        "Planning output only. A qualified human operator must verify airspace, weather, "
        "aircraft condition, route, permissions and mission suitability before any flight."
    )
