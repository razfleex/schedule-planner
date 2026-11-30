from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """Описание ошибки выполнения запроса."""

    detail: str = Field(
        description="Причина ошибки.",
        examples=["Преподаватель не найден."],
    )


class ValidationIssue(BaseModel):
    """Описание отдельной ошибки валидации."""

    loc: list[str | int] = Field(
        description="Расположение некорректного значения.",
        examples=[["body", "id"]],
    )

    msg: str = Field(
        description="Сообщение об ошибке валидации.",
        examples=["Input should be greater than or equal to 1"],
    )

    type: str = Field(
        description="Тип ошибки валидации.",
        examples=["greater_than_equal"],
    )


class ValidationErrorResponse(BaseModel):
    """Ответ при некорректных входящих данных."""

    detail: list[ValidationIssue] = Field(
        description="Перечень ошибок валидации.",
        examples=[
            [
                {
                    "loc": ["body", "id"],
                    "msg": "Input should be greater than or equal to 1",
                    "type": "greater_than_equal",
                }
            ]
        ],
    )
