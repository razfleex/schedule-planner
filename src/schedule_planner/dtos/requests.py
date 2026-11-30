from datetime import time
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from schedule_planner.models import Weekday

MAX_IDENTIFIER = 9007199254740991

Identifier = Annotated[
    int,
    Field(
        ge=1,
        le=MAX_IDENTIFIER,
        description="Уникальный идентификатор сущности.",
        examples=[1],
    ),
]

RequiredText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1),
]


class TeacherRequest(BaseModel):
    """Запрос на создание или изменение преподавателя."""

    id: Identifier
    full_name: RequiredText = Field(
        description="ФИО преподавателя.",
        examples=["Иванов Иван Иванович"],
    )


class GroupRequest(BaseModel):
    """Запрос на создание или изменение учебной группы."""

    id: Identifier
    name: RequiredText = Field(
        description="Наименование учебной группы.",
        examples=["ИВТ-261"],
    )


class SubjectRequest(BaseModel):
    """Запрос на создание или изменение дисциплины."""

    id: Identifier
    name: RequiredText = Field(
        description="Наименование учебной дисциплины.",
        examples=["Программная инженерия"],
    )


class ClassroomRequest(BaseModel):
    """Запрос на создание или изменение аудитории."""

    id: Identifier
    name: RequiredText = Field(
        description="Обозначение аудитории.",
        examples=["Б-305"],
    )


class LessonRequest(BaseModel):
    """Запрос на создание или изменение учебного занятия."""

    id: Identifier

    teacher_id: Identifier = Field(
        description="Идентификатор преподавателя.",
        examples=[1],
    )

    group_id: Identifier = Field(
        description="Идентификатор учебной группы.",
        examples=[1],
    )

    subject_id: Identifier = Field(
        description="Идентификатор учебной дисциплины.",
        examples=[1],
    )

    classroom_id: Identifier = Field(
        description="Идентификатор аудитории.",
        examples=[1],
    )

    day_of_week: Weekday = Field(
        description="День типовой учебной недели.",
        examples=["Понедельник"],
    )

    start_time: time = Field(
        description="Местное время начала занятия.",
        examples=["09:00:00"],
    )

    end_time: time = Field(
        description="Местное время окончания занятия.",
        examples=["10:30:00"],
    )

    @field_validator("start_time", "end_time")
    @classmethod
    def validate_local_time(cls, value: time) -> time:
        """Проверяет отсутствие часового пояса."""
        if value.tzinfo is not None:
            raise ValueError("Время занятия должно быть указано без часового пояса.")

        return value

    @model_validator(mode="after")
    def validate_time(self) -> Self:
        """Проверяет порядок начала и окончания занятия."""
        if self.end_time <= self.start_time:
            raise ValueError(
                "Время окончания занятия должно быть позже времени начала."
            )

        return self
