from typing import Any

from schedule_planner.dtos.errors import ErrorResponse


def api_responses(
    success_code: int,
    *error_codes: int,
    database: bool = True,
) -> dict[int, dict[str, Any]]:
    """Формирует описания возможных ответов REST API."""

    success_descriptions = {
        200: "Запрос успешно выполнен.",
        201: "Сущность успешно создана.",
        204: "Сущность успешно удалена.",
    }

    error_descriptions = {
        400: "Некорректный запрос.",
        404: "Запрашиваемая сущность не найдена.",
        409: "Конфликт данных или нарушение бизнес-правил.",
        422: "Ошибка валидации входящих данных.",
        503: "База данных временно недоступна.",
    }

    responses = {
        success_code: {
            "description": success_descriptions[success_code],
        },
    }

    if database:
        error_codes = (*error_codes, 503)

    for code in error_codes:
        responses[code] = {
            "description": error_descriptions[code],
            "model": ErrorResponse,
        }

    return responses
