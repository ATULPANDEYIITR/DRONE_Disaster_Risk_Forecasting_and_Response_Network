# DRONE Disaster Risk Forecasting and Response Network

A Python decision-support prototype for transparent disaster-risk scoring and conservative drone
resource planning. The service accepts hazard indicators supplied by a caller, calculates a bounded
risk score, and proposes one-drone-per-task assignments under basic payload, battery, wind, and
availability constraints.

> **Operational safety:** This repository is not a certified emergency-management or flight-safety
> system. It does not receive live weather/satellite/sensor data, contain a trained forecasting
> model, calculate safe flight routes, check airspace, or control aircraft. Outputs are proposals
> for qualified human review and must not be used as the sole basis for emergency decisions.

## Features

- Validated hazard observations with coordinate, timestamp, identifier, and numeric bounds.
- Transparent weighted scoring and a caller-supplied trend adjustment over 1–72 hours.
- Five risk bands and advisories for low-confidence or changing conditions.
- Drone allocation that checks aircraft status, payload, configured wind limit, round-trip distance,
  battery reserve, and one assignment per drone.
- Typed HTTP API, health endpoint, OpenAPI documentation in development, and security headers.
- Automated tests, lint/format checks, and Docker/Compose deployment configuration.

## Requirements

- Python 3.11 or newer.
- Docker Engine with the Compose plugin for container deployment.

## Local setup

### Windows PowerShell

\`\`\`powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
python main.py
\`\`\`

### macOS / Linux

\`\`\`bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
cp .env.example .env
python main.py
\`\`\`

The API starts at \`http://127.0.0.1:8000\`. Interactive documentation is available at
\`http://127.0.0.1:8000/docs\` while \`APP_ENV=development\`.

## API usage

### Health

\`\`\`bash
curl http://127.0.0.1:8000/health
\`\`\`

### Create a hazard forecast

\`\`\`bash
curl -X POST http://127.0.0.1:8000/api/v1/forecasts \\
  -H "Content-Type: application/json" \\
  -d '{
    "hazard_id": "FLOOD-001",
    "hazard_type": "flood",
    "latitude": 26.85,
    "longitude": 80.95,
    "severity": 8.0,
    "exposure": 7.0,
    "vulnerability": 6.0,
    "trend_per_24h": 2.0,
    "data_confidence": 0.85,
    "forecast_hours": 24,
    "observed_at": "2026-12-22T12:00:00Z"
  }'
\`\`\`

### Generate a drone response plan

\`\`\`bash
curl -X POST http://127.0.0.1:8000/api/v1/response-plans \\
  -H "Content-Type: application/json" \\
  -d '{
    "reserve_battery_percent": 25,
    "tasks": [{
      "task_id": "SEARCH-001",
      "hazard_id": "FLOOD-001",
      "latitude": 26.86,
      "longitude": 80.96,
      "risk_score": 74,
      "people_at_risk": 500,
      "requested_payload_kg": 1.5,
      "wind_speed_kph": 12
    }],
    "drones": [{
      "drone_id": "DRONE-001",
      "latitude": 26.85,
      "longitude": 80.95,
      "battery_percent": 90,
      "max_flight_distance_km": 50,
      "payload_capacity_kg": 5,
      "cruise_speed_kph": 45,
      "max_wind_speed_kph": 35,
      "status": "available"
    }]
  }'
\`\`\`

The planner returns assignments and explicit reasons for tasks that could not be assigned. Its
battery and time estimates are simplified planning estimates, not guaranteed aircraft performance.

## Configuration

| Variable | Default | Description |
|---|---|---|
| \`APP_ENV\` | \`development\` | \`development\` enables \`/docs\`; \`production\` disables interactive docs. |
| \`HOST\` | \`127.0.0.1\` | Bind address for \`python main.py\`. |
| \`PORT\` | \`8000\` | TCP port, from 1 to 65535. |
| \`LOG_LEVEL\` | \`info\` | Uvicorn log level: \`critical\`, \`error\`, \`warning\`, \`info\`, \`debug\`, or \`trace\`. |

Copy \`.env.example\` to \`.env\` for reference. The application does not automatically load \`.env\`;
export variables in your shell or configure them in your process/container runtime. Never commit
real secrets.

## Tests and quality checks

\`\`\`bash
python -m pip install -e ".[dev]"
ruff format --check .
ruff check .
python -m compileall -q src main.py
pytest -q
\`\`\`

## Docker deployment

\`\`\`bash
docker compose up --build -d
curl http://localhost:8000/health
docker compose logs -f
docker compose down
\`\`\`

The image uses Python 3.12 slim, a non-root user, a read-only root filesystem in Compose, dropped
capabilities, and a health check. Put the service behind an authenticated TLS gateway and restrict
network access. Authentication, persistent storage, rate limiting, and production observability are
not included.

## Architecture and methodology

See [architecture](docs/architecture.md), [model methodology](docs/model-methodology.md), and
[operations](docs/operations.md). \`PLAN.md\` tracks the definition of done; \`PROGRESS.md\` records
implementation status and outstanding work; \`CHANGELOG.md\` records changes.

## Troubleshooting

- **\`ModuleNotFoundError: drone_response\`:** activate the virtual environment and run
  \`python -m pip install -e ".[dev]"\` from the repository root.
- **Port already in use:** set \`PORT\` to an unused port before starting the service.
- **HTTP 422:** inspect the response detail; unknown fields, invalid coordinates, out-of-range
  indicators, duplicate IDs, or timezone-naive timestamps are rejected.
- **No drone assignment:** check drone status, battery reserve, total round-trip distance, payload
  capacity, and configured wind limit. Unassigned tasks include a reason.
- **Container health check fails:** inspect \`docker compose logs\` and verify that port 8000 is
  available inside the container.

## Project status

This is an initial, testable software baseline. Real operational forecasting requires validated
regional hazard data, calibrated hazard-specific models, uncertainty evaluation, independent safety
review, secure integrations, and approval by relevant authorities. The repository does not claim
those capabilities.
