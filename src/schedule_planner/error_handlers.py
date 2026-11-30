import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError
from starlette.exceptions import HTTPException

from schedule_planner.dtos.errors import ErrorResponse

logger = logging.getLogger(__name__)

FIELD_NAMES = {
    "id": "Идентификатор",
    "full_name": "ФИО преподавателя",
    "name": "Наименование",
    "teacher_id": "Идентификатор преподавателя",
    "group_id": "Идентификатор группы",
    "subject_id": "Идентификатор дисциплины",
    "classroom_id": "Идентификатор аудитории",
    "lesson_id": "Идентификатор занятия",
    "day_of_week": "День недели",
    "start_time": "Время начала",
    "end_time": "Время окончания",
}

VALIDATION_MESSAGES = {
    "missing": "обязательное поле",
    "int_parsing": "ожидается целое число",
    "int_type": "ожидается целое число",
    "int_from_float": "ожидается целое число",
    "string_type": "ожидается строка",
    "string_too_short": "значение не должно быть пустым",
    "enum": "указано недопустимое значение",
    "time_parsing": "некорректный формат времени",
    "time_type": "некорректное значение времени",
    "json_invalid": "некорректный формат JSON",
    "model_type": "ожидается объект JSON",
    "model_attributes_type": "ожидается объект JSON",
}

HTTP_MESSAGES = {
    400: "Некорректный запрос.",
    404: "Запрашиваемый ресурс не найден.",
    405: "Метод запроса не поддерживается.",
}


def error_response(
    status_code: int,
    detail: str,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    """Создаёт ответ в едином формате ошибок."""
    return JSONResponse(
        status_code=status_code,
        content=ErrorResponse(detail=detail).model_dump(),
        headers=headers,
    )


async def handle_http_exception(
    request: Request,
    exc: HTTPException,
) -> JSONResponse:
    """Обрабатывает ожидаемые HTTP-ошибки приложения."""
    detail = exc.detail

    if not isinstance(detail, str) or detail in (
        "Bad Request",
        "Not Found",
        "Method Not Allowed",
        "There was an error parsing the body",
    ):
        detail = HTTP_MESSAGES.get(
            exc.status_code,
            "Не удалось выполнить запрос.",
        )

    return error_response(
        exc.status_code,
        detail,
        headers=exc.headers,
    )


async def handle_validation_exception(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Преобразует ошибки валидации в понятное сообщение."""
    messages = []

    for error in exc.errors():
        error_type = error["type"]
        location = error.get("loc", ())
        context = error.get("ctx") or {}

        field = next(
            (
                FIELD_NAMES[part]
                for part in reversed(location)
                if isinstance(part, str) and part in FIELD_NAMES
            ),
            None,
        )

        if error_type == "greater_than_equal":
            message = f"значение должно быть не меньше {context['ge']}"
        elif error_type == "less_than_equal":
            message = f"значение должно быть не больше {context['le']}"
        elif error_type == "value_error":
            message = error["msg"].removeprefix("Value error, ")
        else:
            message = VALIDATION_MESSAGES.get(
                error_type,
                "некорректное значение",
            )

        if field is not None:
            message = f"{field}: {message}"

        messages.append(message)

    detail = "; ".join(messages)

    return error_response(
        422,
        detail or "Некорректные входящие данные.",
    )


async def handle_integrity_exception(
    request: Request,
    exc: IntegrityError,
) -> JSONResponse:
    """Обрабатывает нарушение ограничений базы данных."""
    return error_response(
        409,
        "Операция нарушает ограничения базы данных.",
    )


async def handle_operational_exception(
    request: Request,
    exc: OperationalError,
) -> JSONResponse:
    """Обрабатывает недоступность базы данных."""
    logger.warning(
        "Не удалось выполнить операцию с базой данных.",
        exc_info=exc,
    )

    return error_response(
        503,
        "База данных временно недоступна. Повторите запрос позже.",
    )
