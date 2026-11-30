from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from schedule_planner.dependencies import CatalogServiceDep, ScheduleServiceDep
from schedule_planner.dtos.requests import MAX_IDENTIFIER
from schedule_planner.models import Weekday

router = APIRouter(
    include_in_schema=False,
)

templates = Jinja2Templates(
    directory=Path(__file__).resolve().parents[1] / "templates",
)

FilterId = Annotated[
    int | None,
    Query(ge=1, le=MAX_IDENTIFIER),
]


@router.get("/", response_class=HTMLResponse)
def schedule_page(
    request: Request,
    service: ScheduleServiceDep,
    catalog: CatalogServiceDep,
    teacher_id: FilterId = None,
    group_id: FilterId = None,
    classroom_id: FilterId = None,
    day_of_week: Weekday | None = None,
) -> HTMLResponse:
    """Отображает учебное расписание с учётом фильтров."""
    day_order = {day: index for index, day in enumerate(Weekday)}

    lessons = sorted(
        service.filter_lessons(
            teacher_id=teacher_id,
            group_id=group_id,
            classroom_id=classroom_id,
            day_of_week=day_of_week,
        ),
        key=lambda lesson: (
            day_order[lesson.day_of_week],
            lesson.start_time,
            lesson.id,
        ),
    )

    teachers = sorted(
        catalog.get_all_teachers(),
        key=lambda item: item.full_name,
    )
    groups = sorted(
        catalog.get_all_groups(),
        key=lambda item: item.name,
    )
    subjects = sorted(
        catalog.get_all_subjects(),
        key=lambda item: item.name,
    )
    classrooms = sorted(
        catalog.get_all_classrooms(),
        key=lambda item: item.name,
    )

    filters = {
        "teacher_id": teacher_id,
        "group_id": group_id,
        "classroom_id": classroom_id,
        "day_of_week": day_of_week,
    }

    return templates.TemplateResponse(
        request=request,
        name="schedule.html",
        context={
            "lessons": lessons,
            "teachers": teachers,
            "groups": groups,
            "subjects": subjects,
            "classrooms": classrooms,
            "weekdays": list(Weekday),
            "filters": filters,
            "has_filters": any(value is not None for value in filters.values()),
            "can_create": all((teachers, groups, subjects, classrooms)),
        },
    )


@router.get("/ui/catalogs", response_class=HTMLResponse)
def catalog_page(
    request: Request,
    service: CatalogServiceDep,
    catalog: str = "teachers",
) -> HTMLResponse:
    """Отображает выбранный справочник."""
    catalogs = {
        "teachers": (
            "Преподаватели",
            "full_name",
            "ФИО преподавателя",
            service.get_all_teachers,
        ),
        "groups": (
            "Учебные группы",
            "name",
            "Наименование группы",
            service.get_all_groups,
        ),
        "subjects": (
            "Дисциплины",
            "name",
            "Наименование дисциплины",
            service.get_all_subjects,
        ),
        "classrooms": (
            "Аудитории",
            "name",
            "Обозначение аудитории",
            service.get_all_classrooms,
        ),
    }

    if catalog not in catalogs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Справочник не найден.",
        )

    title, field, field_label, get_items = catalogs[catalog]
    items = sorted(get_items(), key=lambda item: item.id)

    return templates.TemplateResponse(
        request=request,
        name="catalogs.html",
        context={
            "catalog": catalog,
            "catalogs": {key: value[0] for key, value in catalogs.items()},
            "catalog_title": title,
            "field": field,
            "field_label": field_label,
            "items": items,
        },
    )
