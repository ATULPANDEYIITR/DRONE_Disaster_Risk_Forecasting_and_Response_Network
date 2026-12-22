# Operations guide

## Local service

Install the package and start the API with \`python main.py\`. Set \`HOST\`, \`PORT\`, and \`LOG_LEVEL\`
through the process environment when needed. \`APP_ENV=production\` disables interactive API
documentation.

## Container deployment

Build and start with \`docker compose up --build -d\`. The Compose service binds the configured host
port to container port 8000 on the local loopback interface by default. Check readiness with
\`curl http://localhost:8000/health\`.

The container runs as a non-root user with a read-only root filesystem, dropped Linux capabilities,
and no-new-privileges. Deploy behind an authenticated gateway or private network; no authentication
is built into this prototype. Configure TLS, request limits, monitoring, backups (if persistence is
added), and access controls at the platform boundary.

## Health and observability

Use \`/health\` for process readiness. The application currently emits standard Uvicorn logs and does
not collect metrics, traces, audit events, or user data. Add production observability before any
operational deployment.

## Rollback

Redeploy the previously validated container image or restore a known-good Git commit. Do not edit
running containers manually. Keep model version and input provenance with downstream operational
records if the project is extended to persist decisions.
