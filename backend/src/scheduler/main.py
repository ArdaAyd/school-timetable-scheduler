"""FastAPI application entrypoint.

Keep this thin: it wires the app together and maps domain errors to HTTP responses.
Business logic lives in `services`, data access in `repositories`, and the scheduling
algorithm in `engine`.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from scheduler.api import (
    curriculum,
    grade_groups,
    schedules,
    school_classes,
    schools,
    subjects,
    teachers,
)
from scheduler.core.config import settings
from scheduler.services.errors import BusinessRuleError, ConflictError, NotFoundError

app = FastAPI(title=settings.app_name)

# PoC: allow the local Next.js dev server (and any origin) to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(schools.router)
app.include_router(grade_groups.router)
app.include_router(teachers.router)
app.include_router(school_classes.router)
app.include_router(subjects.router)
app.include_router(curriculum.router)
app.include_router(schedules.router)


@app.exception_handler(NotFoundError)
def _handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(BusinessRuleError)
def _handle_business_rule(request: Request, exc: BusinessRuleError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(ConflictError)
def _handle_conflict(request: Request, exc: ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe used by Docker Compose / CI."""
    return {"status": "ok"}
