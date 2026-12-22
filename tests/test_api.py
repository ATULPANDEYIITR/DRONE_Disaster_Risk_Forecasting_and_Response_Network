from __future__ import annotations

import asyncio
from typing import Any

from httpx import ASGITransport, AsyncClient, Response

from drone_response.api import app


def api_request(method: str, path: str, **kwargs: Any) -> Response:
    async def send_request() -> Response:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.request(method, path, **kwargs)

    return asyncio.run(send_request())


def test_health_endpoint() -> None:
    response = api_request("GET", "/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.headers["x-content-type-options"] == "nosniff"


def test_forecast_endpoint_returns_valid_result() -> None:
    response = api_request(
        "POST",
        "/api/v1/forecasts",
        json={
            "hazard_id": "HZ-API",
            "hazard_type": "flood",
            "latitude": 26.85,
            "longitude": 80.95,
            "severity": 8,
            "exposure": 7,
            "vulnerability": 6,
            "forecast_hours": 24,
        },
    )
    assert response.status_code == 200
    assert response.json()["risk_level"] == "very_high"
    assert 0 <= response.json()["risk_score"] <= 100


def test_forecast_endpoint_rejects_invalid_input() -> None:
    response = api_request(
        "POST",
        "/api/v1/forecasts",
        json={
            "hazard_id": "HZ-BAD",
            "hazard_type": "flood",
            "latitude": 100,
            "longitude": 0,
            "severity": 8,
            "exposure": 7,
            "vulnerability": 6,
        },
    )
    assert response.status_code == 422


def test_response_planning_endpoint() -> None:
    response = api_request(
        "POST",
        "/api/v1/response-plans",
        json={
            "tasks": [
                {
                    "task_id": "TASK-API",
                    "hazard_id": "HZ-API",
                    "latitude": 26.86,
                    "longitude": 80.96,
                    "risk_score": 90,
                    "people_at_risk": 100,
                    "requested_payload_kg": 1,
                    "wind_speed_kph": 10,
                }
            ],
            "drones": [
                {
                    "drone_id": "DR-API",
                    "latitude": 26.85,
                    "longitude": 80.95,
                    "battery_percent": 90,
                    "max_flight_distance_km": 50,
                    "payload_capacity_kg": 5,
                }
            ],
        },
    )
    assert response.status_code == 200
    assert response.json()["assigned_tasks"] == 1
    assert "human operator" in response.json()["operational_note"]
