from pathlib import Path

from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from schedule_planner.dependencies import CatalogServiceDep, ScheduleServiceDep
from schedule_planner.models import Weekday

router = APIRouter(
    include_in_schema=False,
)

templates = Jinja2Templates(
    directory=Path(__file__).resolve().parents[1] / "templates",
)


@router.get("/", response_class=HTMLResponse)
def schedule_page(
    request: Request,
    service: ScheduleServiceDep,
) -> HTMLResponse:
    """Отображает страницу учебного расписания."""
    day_order = {day: index for index, day in enumerate(Weekday)}

    lessons = sorted(
        service.get_all_lessons(),
        key=lambda lesson: (
            day_order[lesson.day_of_week],
            lesson.start_time,
            lesson.id,
        ),
    )

    return templates.TemplateResponse(
        request=request,
        name="schedule.html",
        context={
            "lessons": lessons,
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
