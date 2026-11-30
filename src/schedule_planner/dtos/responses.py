from datetime import time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from schedule_planner.models import Weekday


class TeacherResponse(BaseModel):
    """Данные преподавателя."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(
        description="Идентификатор преподавателя.",
        examples=[1],
    )

    full_name: str = Field(
        description="ФИО преподавателя.",
        examples=["Иванов Иван Иванович"],
    )


class GroupResponse(BaseModel):
    """Данные учебной группы."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(
        description="Идентификатор учебной группы.",
        examples=[1],
    )

    name: str = Field(
        description="Наименование учебной группы.",
        examples=["ИВТ-261"],
    )


class SubjectResponse(BaseModel):
    """Данные учебной дисциплины."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(
        description="Идентификатор дисциплины.",
        examples=[1],
    )

    name: str = Field(
        description="Наименование учебной дисциплины.",
        examples=["Программная инженерия"],
    )


class ClassroomResponse(BaseModel):
    """Данные аудитории."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(
        description="Идентификатор аудитории.",
        examples=[1],
    )

    name: str = Field(
        description="Обозначение аудитории.",
        examples=["Б-305"],
    )


class LessonResponse(BaseModel):
    """Данные учебного занятия."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(
        description="Идентификатор занятия.",
        examples=[1],
    )

    teacher: TeacherResponse = Field(
        description="Преподаватель занятия.",
        examples=[
            {"id": 1, "full_name": "Иванов Иван Иванович"},
        ],
    )

    group: GroupResponse = Field(
        description="Учебная группа.",
        examples=[
            {"id": 1, "name": "ИВТ-261"},
        ],
    )

    subject: SubjectResponse = Field(
        description="Учебная дисциплина.",
        examples=[
            {"id": 1, "name": "Программная инженерия"},
        ],
    )

    classroom: ClassroomResponse = Field(
        description="Аудитория занятия.",
        examples=[
            {"id": 1, "name": "Б-305"},
        ],
    )

    day_of_week: Weekday = Field(
        description="День учебной недели.",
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


class HealthResponse(BaseModel):
    """Состояние доступности приложения."""

    status: Literal["ok"] = Field(
        description="Признак доступности приложения.",
        examples=["ok"],
    )
