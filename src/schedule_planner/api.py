from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError, OperationalError
from starlette.exceptions import HTTPException

from schedule_planner.dtos.responses import HealthResponse
from schedule_planner.error_handlers import (
    handle_http_exception,
    handle_integrity_exception,
    handle_operational_exception,
    handle_validation_exception,
)
from schedule_planner.routers.classrooms import router as classrooms_router
from schedule_planner.routers.groups import router as groups_router
from schedule_planner.routers.lessons import router as lessons_router
from schedule_planner.routers.openapi import api_responses
from schedule_planner.routers.subjects import router as subjects_router
from schedule_planner.routers.teachers import router as teachers_router
from schedule_planner.routers.web import router as web_router

app = FastAPI(
    title="Schedule Planner",
    description="API для планирования учебных занятий и расписаний",
    version="0.1.0",
)

app.add_exception_handler(
    HTTPException,
    handle_http_exception,
)

app.add_exception_handler(
    RequestValidationError,
    handle_validation_exception,
)

app.add_exception_handler(
    IntegrityError,
    handle_integrity_exception,
)

app.add_exception_handler(
    OperationalError,
    handle_operational_exception,
)

app.mount(
    "/static",
    StaticFiles(
        directory=Path(__file__).resolve().parent / "static",
    ),
    name="static",
)

app.include_router(teachers_router)
app.include_router(groups_router)
app.include_router(subjects_router)
app.include_router(classrooms_router)
app.include_router(lessons_router)
app.include_router(web_router)


@app.get(
    "/health",
    tags=["System"],
    response_model=HealthResponse,
    summary="Проверить доступность приложения",
    description="Возвращает текущий статус доступности REST API.",
    responses=api_responses(200, database=False),
)
def health_check() -> HealthResponse:
    """Проверяет доступность API."""
    return HealthResponse(status="ok")
