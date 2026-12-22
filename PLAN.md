# Project plan

## Purpose

Build a transparent, human-in-the-loop decision-support API that converts supplied hazard indicators
into a bounded risk assessment and proposes constrained drone-to-task assignments. The intended
scope is disaster-risk analysis and response planning, not autonomous aircraft control or certified
emergency dispatch.

## Definition of done

### Software baseline

- [x] Inspect the repository and document the original baseline.
- [x] Preserve the original commit on the `backup-before-agent` recovery branch.
- [x] Define and document the product boundary, scoring assumptions, and limitations.
- [x] Implement strict hazard, drone, and task request models.
- [x] Implement deterministic weighted risk scoring and caller-supplied trend adjustment.
- [x] Implement one-task-per-drone planning with battery, payload, status, distance, and wind checks.
- [x] Expose health, forecast, and response-planning API endpoints.
- [x] Add unit and API tests for valid inputs, invalid inputs, and planning edge cases.
- [x] Add packaging metadata, example configuration, and secret-safe ignore rules.
- [x] Add CI for Python 3.11, 3.12, and 3.13, including lint, format, compile, tests, and API startup.
- [x] Validate Compose configuration, build the Docker image, and run a hardened container health check.
- [x] Document setup, configuration, usage, architecture, methodology, operations, and security.
- [x] Verify a fresh GitHub-hosted checkout with successful dependency installation and all CI checks.

### Operational production release

These requirements are intentionally not claimed as complete. They require trusted external data,
domain validation, safety ownership, or deployment credentials that were not present in the repository.

- [ ] Integrate provenance-tracked and validated regional hazard, weather, exposure, and telemetry data.
- [ ] Develop and independently evaluate hazard-specific predictive models on representative historical data.
- [ ] Calibrate uncertainty and measure false alarms, missed events, lead time, and geographic/subgroup performance.
- [ ] Add route, terrain, airspace, weather, aircraft, and regulatory safety validation with qualified aviation review.
- [ ] Add production identity/access control, audit retention, rate limits, monitoring, and incident procedures.
- [ ] Deploy to an approved hosting environment with an authenticated operational owner.
- [ ] Create a release tag after production release criteria are met and tag creation is available.

## Prioritized milestones

1. **Preservation and discovery** — completed. Original commit preserved on a backup branch.
2. **Core API and decision engine** — completed as a tested software baseline.
3. **Quality and runtime verification** — completed on clean GitHub-hosted runners.
4. **Container delivery** — Docker and Compose configuration built and smoke-tested in CI.
5. **Operational validation** — pending representative data, calibrated models, safety integrations, and independent review.
6. **Hosted release** — pending a deployment target and credentials; release tag creation is not supported by the connected GitHub actions in this session.

## Design decisions

- Python 3.11+ and FastAPI provide a small typed API.
- Risk scoring is a deterministic weighted baseline, not a trained or validated machine-learning model.
- Hazard indicators and trend values are supplied by the caller; the service has no live data integration.
- Drone planning is advisory only. It does not generate flight paths, check controlled airspace, or transmit flight commands.
- The service is stateless. No database, external provider, paid service, new repository visibility, or license change is introduced.
