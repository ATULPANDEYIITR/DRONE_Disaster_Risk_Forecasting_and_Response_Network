# Architecture

## Components

1. **API layer** (\`src/drone_response/api.py\`): FastAPI routes for health, risk forecasts, and
   response planning. Pydantic models reject unknown fields and validate request boundaries.
2. **Domain models** (\`models.py\`): hazard observations, forecast results, drone assets, response
   tasks, assignments, and explicit unassigned outcomes.
3. **Decision engine** (\`engine.py\`): deterministic weighted scoring, Haversine distance, and a
   greedy one-drone-per-task allocator with conservative constraints.
4. **Runtime** (\`main.py\`): local Uvicorn entry point; Docker runs the ASGI application directly.

## Data flow

A caller submits a hazard observation. The engine computes a baseline score and applies the
caller-supplied trend over the requested horizon. A separate response-planning request supplies
candidate tasks and drone inventory. The planner sorts tasks by a transparent priority score and
selects an eligible unused aircraft based on estimated time and battery use. Ineligible tasks are
returned with reasons rather than silently discarded.

## Boundaries

The service is stateless and has no database, authentication, live sensor integration, map routing,
weather feed, geospatial boundary dataset, or flight-control adapter. Coordinates are used only for
great-circle distance estimates. Obstacles, terrain, restricted airspace, communications loss,
weather uncertainty, payload handling, and regulatory constraints require external validation.

## Extension points

Future integrations should be added behind provider interfaces with explicit source timestamps,
provenance, confidence, timeout handling, and validation. Persistent mission state requires an
access-controlled data store, audit records, retention policy, and operational ownership. Flight
integration must remain disabled by default and be subject to qualified human authorization.
