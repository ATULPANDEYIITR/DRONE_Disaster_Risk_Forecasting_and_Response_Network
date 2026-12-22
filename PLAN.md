# Project plan

## Project purpose

Build a transparent, human-in-the-loop decision-support service that turns supplied hazard
indicators into a bounded risk assessment and proposes conservative drone-to-task assignments.
The project does not claim to provide authoritative emergency forecasts, live sensor ingestion,
autonomous flight control, airspace approval, or a certified safety system.

## Definition of done

- [x] Document the existing baseline and preserve its original commit on a backup ref.
- [x] Define the product boundary, assumptions, and risk-scoring methodology.
- [x] Implement validated hazard input and deterministic forecast scoring.
- [x] Implement constrained drone/task matching with battery, payload, status, and wind limits.
- [x] Expose health, forecast, and response-planning HTTP endpoints.
- [x] Add unit and API tests for normal, invalid, and edge-case inputs.
- [x] Add dependency metadata, example environment configuration, and secret-safe ignore rules.
- [x] Add CI for supported Python versions, lint, formatting, compilation, and tests.
- [x] Add container and Compose deployment configuration with non-root and read-only defaults.
- [x] Document setup, usage, API examples, architecture, model limitations, security, and operations.
- [ ] Verify a fresh clone using the repository README and confirm a green remote CI run.
- [ ] Create a release tag after all verification gates pass.

## Milestones

1. **Baseline and preservation**: inspect repository state, verify write access, retain a recovery ref.
2. **Core engine**: implement transparent risk scoring and bounded drone allocation.
3. **Service interface**: expose typed API routes and safe defaults.
4. **Quality gates**: add meaningful unit/API tests, lint, formatting, and CI.
5. **Operations**: provide Docker/Compose configuration and deployment guidance.
6. **Release verification**: fresh-clone verification, remote CI review, release tag.

## Design decisions

- Python 3.11+ and FastAPI provide a small typed service surface.
- The initial forecast is a deterministic weighted baseline, not a trained or validated ML model.
- Hazard inputs are supplied by the caller; no live data source or credential is assumed.
- Drone planning is a proposal only. It uses round-trip distance, payload, battery reserve,
  configured wind limits, and availability status. It never sends flight commands.
- No database, external provider, paid service, new repository visibility, or license change is added.
