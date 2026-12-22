# Security policy

## Scope

This repository is a decision-support prototype. It is not certified for emergency operations,
flight safety, or life-critical use. Do not submit credentials, personal data, protected locations,
or sensitive operational details in issues or API examples.

## Reporting a vulnerability

Do not publish exploitable details in a public issue. Use GitHub's private vulnerability reporting
feature for this repository when available, or contact the repository owner through a trusted
private channel. Include the affected commit, impact, and a minimal reproduction.

## Current safeguards

- Request models reject unknown fields and validate numeric, identifier, and coordinate bounds.
- API responses include baseline browser security headers.
- The service does not enable permissive cross-origin access by default.
- Container defaults use a non-root user, read-only root filesystem, dropped capabilities, and
  \`no-new-privileges\`.
- Secrets and local environment files are excluded from version control.

## Operational requirements

Run dependency and image scanning in the deployment pipeline, restrict API network exposure,
rotate any credentials used by future integrations, and require human approval before operational
use. Validate the model against representative local data before using it to prioritize resources.
