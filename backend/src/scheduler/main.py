"""FastAPI application entrypoint.

Keep this thin: it wires the app together and maps domain errors to HTTP responses.
Business logic lives in `services`, data access in `repositories`, and the scheduling
algorithm in `engine`.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from scheduler.api import teachers
from scheduler.core.config import settings
from scheduler.services.errors import BusinessRuleError, NotFoundError

app = FastAPI(title=settings.app_name)
app.include_router(teachers.router)


@app.exception_handler(NotFoundError)
def _handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(BusinessRuleError)
def _handle_business_rule(request: Request, exc: BusinessRuleError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe used by Docker Compose / CI."""
    return {"status": "ok"}
