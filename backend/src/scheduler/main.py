"""FastAPI application entrypoint.

Keep this thin: it only wires the app together. Business logic lives in `services`,
data access in `repositories`, and the scheduling algorithm in `engine`.
"""

from fastapi import FastAPI

from scheduler.core.config import settings

app = FastAPI(title=settings.app_name)


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe used by Docker Compose / CI."""
    return {"status": "ok"}
