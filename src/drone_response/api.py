"""FastAPI application exposing forecasting and response-planning endpoints."""

from __future__ import annotations

import os
from typing import Any

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from . import __version__
from .engine import forecast_risk, plan_response
from .models import HazardObservation, ResponsePlanRequest

APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
if APP_ENV not in {"development", "production"}:
    raise RuntimeError("APP_ENV must be either 'development' or 'production'")

app = FastAPI(
    title="DRONE Disaster Risk Forecasting and Response Network",
    description=(
        "A transparent, human-in-the-loop prototype for hazard risk scoring and drone "
        "resource planning. It does not ingest live data or control aircraft."
    ),
    version=__version__,
    docs_url="/docs" if APP_ENV == "development" else None,
    redoc_url="/redoc" if APP_ENV == "development" else None,
)


@app.middleware("http")
async def add_security_headers(request: Any, call_next: Any) -> Any:
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response


@app.exception_handler(ValueError)
async def handle_value_error(request: Any, exc: ValueError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.get("/", tags=["service"])
async def root() -> dict[str, str]:
    return {
        "name": "DRONE Disaster Risk Forecasting and Response Network",
        "version": __version__,
        "status": "ready",
        "documentation": "/docs" if APP_ENV == "development" else "disabled in production",
    }


@app.get("/health", tags=["service"])
async def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.post("/api/v1/forecasts", tags=["forecast"])
async def create_forecast(observation: HazardObservation) -> dict[str, Any]:
    """Score one user-supplied hazard observation over its requested horizon."""
    return forecast_risk(observation).model_dump(mode="json")


@app.post("/api/v1/response-plans", tags=["response"])
async def create_response_plan(request: ResponsePlanRequest) -> dict[str, Any]:
    """Create a conservative planning proposal from supplied tasks and drone assets."""
    return plan_response(request).model_dump(mode="json")
