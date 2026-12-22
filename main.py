"""Local application entry point."""

from __future__ import annotations

import os

import uvicorn


def main() -> None:
    host = os.getenv("HOST", "127.0.0.1")
    try:
        port = int(os.getenv("PORT", "8000"))
    except ValueError as exc:
        raise SystemExit("PORT must be an integer between 1 and 65535") from exc
    if not 1 <= port <= 65535:
        raise SystemExit("PORT must be an integer between 1 and 65535")
    log_level = os.getenv("LOG_LEVEL", "info").strip().lower()
    valid_levels = {"critical", "error", "warning", "info", "debug", "trace"}
    if log_level not in valid_levels:
        raise SystemExit("LOG_LEVEL must be critical, error, warning, info, debug, or trace")
    uvicorn.run("drone_response.api:app", host=host, port=port, log_level=log_level)


if __name__ == "__main__":
    main()
