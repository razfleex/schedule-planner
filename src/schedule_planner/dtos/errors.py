from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """Описание ошибки выполнения запроса."""

    detail: str = Field(
        description="Человекочитаемая причина ошибки.",
        examples=[
            "Преподаватель не найден.",
            "Идентификатор: значение должно быть не меньше 1",
        ],
    )
