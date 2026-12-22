from __future__ import annotations

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from drone_response.engine import classify_risk, forecast_risk, haversine_km, plan_response
from drone_response.models import (
    Drone,
    DroneStatus,
    HazardObservation,
    HazardType,
    ResponsePlanRequest,
    ResponseTask,
    RiskLevel,
)


def observation(**overrides: object) -> HazardObservation:
    values: dict[str, object] = {
        "hazard_id": "HZ-001",
        "hazard_type": HazardType.FLOOD,
        "latitude": 26.85,
        "longitude": 80.95,
        "severity": 8,
        "exposure": 7,
        "vulnerability": 6,
        "trend_per_24h": 2,
        "data_confidence": 0.9,
        "forecast_hours": 24,
        "observed_at": datetime(2026, 12, 22, 12, tzinfo=UTC),
    }
    values.update(overrides)
    return HazardObservation(**values)


def drone(**overrides: object) -> Drone:
    values: dict[str, object] = {
        "drone_id": "DR-01",
        "latitude": 26.85,
        "longitude": 80.95,
        "battery_percent": 90,
        "max_flight_distance_km": 50,
        "payload_capacity_kg": 5,
        "cruise_speed_kph": 50,
        "max_wind_speed_kph": 35,
        "status": DroneStatus.AVAILABLE,
    }
    values.update(overrides)
    return Drone(**values)


def task(**overrides: object) -> ResponseTask:
    values: dict[str, object] = {
        "task_id": "TASK-01",
        "hazard_id": "HZ-001",
        "latitude": 26.86,
        "longitude": 80.96,
        "risk_score": 85,
        "people_at_risk": 500,
        "requested_payload_kg": 2,
        "wind_speed_kph": 10,
    }
    values.update(overrides)
    return ResponseTask(**values)


def test_forecast_uses_documented_weights_and_trend() -> None:
    result = forecast_risk(observation())
    assert result.baseline_score == 73.0
    assert result.expected_change == 2.0
    assert result.risk_score == 75.0
    assert result.risk_level == RiskLevel.VERY_HIGH


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (0, RiskLevel.LOW),
        (19.99, RiskLevel.LOW),
        (20, RiskLevel.MODERATE),
        (40, RiskLevel.HIGH),
        (60, RiskLevel.VERY_HIGH),
        (80, RiskLevel.CRITICAL),
        (100, RiskLevel.CRITICAL),
    ],
)
def test_risk_bands(score: float, expected: RiskLevel) -> None:
    assert classify_risk(score) == expected


def test_forecast_score_is_clamped_to_supported_range() -> None:
    rising = forecast_risk(
        observation(severity=10, exposure=10, vulnerability=10, trend_per_24h=10)
    )
    falling = forecast_risk(
        observation(severity=0, exposure=0, vulnerability=0, trend_per_24h=-10)
    )
    assert rising.risk_score == 100
    assert falling.risk_score == 0


def test_low_confidence_is_reported() -> None:
    result = forecast_risk(observation(data_confidence=0.2))
    assert any("confidence is low" in item for item in result.advisories)


def test_timezone_is_required() -> None:
    with pytest.raises(ValidationError, match="timezone"):
        observation(observed_at=datetime(2026, 12, 22))


def test_coordinates_and_extra_fields_are_rejected() -> None:
    with pytest.raises(ValidationError):
        observation(latitude=91)
    with pytest.raises(ValidationError):
        observation(unexpected_field=True)


def test_haversine_same_coordinate_is_zero() -> None:
    assert haversine_km(26.85, 80.95, 26.85, 80.95) == 0


def test_response_plan_assigns_eligible_drone_and_keeps_reserve() -> None:
    result = plan_response(ResponsePlanRequest(tasks=[task()], drones=[drone()]))
    assert result.assigned_tasks == 1
    assert result.unassigned_tasks == 0
    assert result.assignments[0].drone_id == "DR-01"
    assert result.assignments[0].projected_landing_battery_percent >= 25


def test_response_plan_respects_payload_weather_and_battery() -> None:
    payload = plan_response(
        ResponsePlanRequest(tasks=[task(requested_payload_kg=10)], drones=[drone()])
    )
    weather = plan_response(
        ResponsePlanRequest(tasks=[task(wind_speed_kph=60)], drones=[drone()])
    )
    battery = plan_response(
        ResponsePlanRequest(tasks=[task()], drones=[drone(battery_percent=25)])
    )
    assert "payload" in payload.unassigned[0].reason
    assert "wind" in weather.unassigned[0].reason
    assert "battery" in battery.unassigned[0].reason


def test_non_available_drone_is_never_assigned() -> None:
    result = plan_response(
        ResponsePlanRequest(tasks=[task()], drones=[drone(status=DroneStatus.MAINTENANCE)])
    )
    assert result.assigned_tasks == 0


def test_each_drone_is_assigned_at_most_once() -> None:
    result = plan_response(
        ResponsePlanRequest(
            tasks=[task(task_id="T-1"), task(task_id="T-2", risk_score=50)],
            drones=[drone()],
        )
    )
    assert result.assigned_tasks == 1
    assert result.unassigned_tasks == 1
    assert result.assignments[0].task_id == "T-1"


def test_highest_priority_task_is_processed_first() -> None:
    result = plan_response(
        ResponsePlanRequest(
            tasks=[task(task_id="LOW", risk_score=10), task(task_id="HIGH", risk_score=90)],
            drones=[drone(drone_id="A"), drone(drone_id="B", latitude=26.851)],
        )
    )
    assert result.assignments[0].task_id == "HIGH"


def test_duplicate_identifiers_are_rejected() -> None:
    with pytest.raises(ValidationError, match="unique"):
        ResponsePlanRequest(tasks=[task(), task()], drones=[drone()])
