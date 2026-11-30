from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from schedule_planner.dependencies import ScheduleServiceDep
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
