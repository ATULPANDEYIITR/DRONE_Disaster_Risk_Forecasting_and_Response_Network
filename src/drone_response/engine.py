"""Deterministic baseline risk scoring and conservative drone/task matching."""

from __future__ import annotations

import math

from .models import (
    Drone,
    DroneAssignment,
    DroneStatus,
    ForecastResult,
    HazardObservation,
    ResponsePlanRequest,
    ResponsePlanResult,
    ResponseTask,
    RiskLevel,
    UnassignedTask,
)

MODEL_VERSION = "transparent-weighted-baseline-v1"


def classify_risk(score: float) -> RiskLevel:
    """Map a bounded 0-100 score to a stable operational band."""
    if not 0 <= score <= 100:
        raise ValueError("risk score must be between 0 and 100")
    if score < 20:
        return RiskLevel.LOW
    if score < 40:
        return RiskLevel.MODERATE
    if score < 60:
        return RiskLevel.HIGH
    if score < 80:
        return RiskLevel.VERY_HIGH
    return RiskLevel.CRITICAL


def forecast_risk(observation: HazardObservation) -> ForecastResult:
    """Calculate a transparent weighted score and a linear trend adjustment.

    Baseline weights: severity 50%, exposure 30%, and vulnerability 20%.
    The caller supplies trend_per_24h; this function does not learn or infer it.
    """
    baseline = 100 * (
        0.50 * observation.severity / 10
        + 0.30 * observation.exposure / 10
        + 0.20 * observation.vulnerability / 10
    )
    expected_change = observation.trend_per_24h * observation.forecast_hours / 24
    score = min(100.0, max(0.0, baseline + expected_change))
    advisories: list[str] = []

    level = classify_risk(score)
    if level == RiskLevel.CRITICAL:
        advisories.append(
            "Critical modeled risk: escalate to incident command and verify field conditions."
        )
    elif level == RiskLevel.VERY_HIGH:
        advisories.append(
            "Very high modeled risk: prioritize field verification and response readiness."
        )
    elif level == RiskLevel.HIGH:
        advisories.append("High modeled risk: increase monitoring and review response resources.")

    if expected_change >= 2:
        advisories.append("The supplied trend indicates increasing risk over the forecast window.")
    elif expected_change <= -2:
        advisories.append(
            "The supplied trend indicates decreasing risk; continue field monitoring."
        )
    if observation.data_confidence < 0.5:
        advisories.append("Input confidence is low; validate source data before operational use.")
    if not advisories:
        advisories.append(
            "Continue routine monitoring and update the assessment when conditions change."
        )

    return ForecastResult(
        hazard_id=observation.hazard_id,
        hazard_type=observation.hazard_type,
        latitude=observation.latitude,
        longitude=observation.longitude,
        baseline_score=round(baseline, 2),
        risk_score=round(score, 2),
        risk_level=level,
        expected_change=round(expected_change, 2),
        forecast_hours=observation.forecast_hours,
        data_confidence=observation.data_confidence,
        observed_at=observation.observed_at,
        model_version=MODEL_VERSION,
        advisories=advisories,
    )


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return great-circle distance between two coordinates in kilometres."""
    earth_radius_km = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    return 2 * earth_radius_km * math.asin(math.sqrt(min(1.0, a)))


def _priority(task: ResponseTask) -> tuple[float, str]:
    """Sort by risk (80%) and capped people-at-risk contribution (20%)."""
    population_component = min(task.people_at_risk, 1000) / 10
    score = 0.8 * task.risk_score + 0.2 * population_component
    return (-score, task.task_id)


def _unassigned_reason(task: ResponseTask, drones: list[Drone], reserve: float) -> str:
    available = [drone for drone in drones if drone.status == DroneStatus.AVAILABLE]
    if not available:
        return "No unused available drone remains for this task."
    if all(task.requested_payload_kg > drone.payload_capacity_kg for drone in available):
        return "No available drone has sufficient payload capacity."
    payload_capable = [d for d in available if task.requested_payload_kg <= d.payload_capacity_kg]
    if all(task.wind_speed_kph > drone.max_wind_speed_kph for drone in payload_capable):
        return "Task wind speed exceeds every payload-capable drone's configured limit."
    weather_capable = [d for d in payload_capable if task.wind_speed_kph <= d.max_wind_speed_kph]
    if weather_capable:
        return "No unused drone meets the battery and round-trip distance reserve."
    return "No eligible drone is available after applying mission constraints."


def plan_response(request: ResponsePlanRequest) -> ResponsePlanResult:
    """Assign at most one task to each eligible drone without issuing flight commands."""
    available = [drone for drone in request.drones if drone.status == DroneStatus.AVAILABLE]
    remaining = available.copy()
    assignments: list[DroneAssignment] = []
    unassigned: list[UnassignedTask] = []

    for task in sorted(request.tasks, key=_priority):
        candidates: list[tuple[float, float, Drone, float]] = []
        for drone in remaining:
            if task.requested_payload_kg > drone.payload_capacity_kg:
                continue
            if task.wind_speed_kph > drone.max_wind_speed_kph:
                continue
            distance = haversine_km(drone.latitude, drone.longitude, task.latitude, task.longitude)
            payload_ratio = task.requested_payload_kg / max(drone.payload_capacity_kg, 0.001)
            mission_distance = 2 * distance * (1 + 0.2 * payload_ratio)
            battery_used = 100 * mission_distance / drone.max_flight_distance_km
            landing_battery = drone.battery_percent - battery_used
            if landing_battery < request.reserve_battery_percent:
                continue
            eta_minutes = 120 * distance / drone.cruise_speed_kph
            candidates.append((eta_minutes, battery_used, drone, distance))

        if not candidates:
            unassigned.append(
                UnassignedTask(
                    task_id=task.task_id,
                    reason=_unassigned_reason(task, remaining, request.reserve_battery_percent),
                )
            )
            continue

        eta, battery_used, selected, distance = min(
            candidates, key=lambda item: (item[0], item[1], item[2].drone_id)
        )
        remaining.remove(selected)
        assignments.append(
            DroneAssignment(
                task_id=task.task_id,
                hazard_id=task.hazard_id,
                drone_id=selected.drone_id,
                one_way_distance_km=round(distance, 3),
                round_trip_distance_km=round(2 * distance, 3),
                estimated_round_trip_minutes=round(eta, 2),
                estimated_battery_used_percent=round(battery_used, 2),
                projected_landing_battery_percent=round(selected.battery_percent - battery_used, 2),
            )
        )

    return ResponsePlanResult(
        assignments=assignments,
        unassigned=unassigned,
        total_tasks=len(request.tasks),
        assigned_tasks=len(assignments),
        unassigned_tasks=len(unassigned),
        reserve_battery_percent=request.reserve_battery_percent,
    )
