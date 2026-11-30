from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Response, status

from schedule_planner.dependencies import CatalogServiceDep, UnitOfWorkDep
from schedule_planner.dtos.requests import MAX_IDENTIFIER, ClassroomRequest
from schedule_planner.dtos.responses import ClassroomResponse
from schedule_planner.models import Classroom
from schedule_planner.routers.openapi import api_responses

router = APIRouter(
    prefix="/classrooms",
    tags=["Classrooms"],
)

ClassroomId = Annotated[
    int,
    Path(
        ge=1,
        le=MAX_IDENTIFIER,
        description="Идентификатор аудитории.",
        examples=[1],
    ),
]


@router.get(
    "",
    response_model=list[ClassroomResponse],
    summary="Получить список аудиторий",
    description="Возвращает все зарегистрированные аудитории.",
    responses=api_responses(200),
)
def get_classrooms(
    service: CatalogServiceDep,
) -> list[ClassroomResponse]:
    """Возвращает список аудиторий."""
    return [
        ClassroomResponse.model_validate(classroom)
        for classroom in service.get_all_classrooms()
    ]


@router.get(
    "/{classroom_id}",
    response_model=ClassroomResponse,
    summary="Получить аудиторию",
    description="Возвращает аудиторию по её идентификатору.",
    responses=api_responses(200, 404, 422),
)
def get_classroom(
    classroom_id: ClassroomId,
    service: CatalogServiceDep,
) -> ClassroomResponse:
    """Возвращает аудиторию по идентификатору."""
    classroom = service.get_classroom_by_id(classroom_id)

    if classroom is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Аудитория не найдена.",
        )

    return ClassroomResponse.model_validate(classroom)


@router.post(
    "",
    response_model=ClassroomResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Добавить аудиторию",
    description="Создаёт аудиторию с уникальным идентификатором.",
    responses=api_responses(201, 409, 422),
)
def create_classroom(
    request: ClassroomRequest,
    service: CatalogServiceDep,
    unit_of_work: UnitOfWorkDep,
) -> ClassroomResponse:
    """Добавляет аудиторию."""
    try:
        classroom = service.add_classroom(Classroom(request.id, request.name))
        response = ClassroomResponse.model_validate(classroom)
        unit_of_work.commit()
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return response


@router.put(
    "/{classroom_id}",
    response_model=ClassroomResponse,
    summary="Изменить аудиторию",
    description="Обновляет данные существующей аудитории.",
    responses=api_responses(200, 400, 404, 409, 422),
)
def update_classroom(
    classroom_id: ClassroomId,
    request: ClassroomRequest,
    service: CatalogServiceDep,
    unit_of_work: UnitOfWorkDep,
) -> ClassroomResponse:
    """Обновляет данные аудитории."""
    if classroom_id != request.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Идентификаторы должны совпадать.",
        )

    if service.get_classroom_by_id(classroom_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Аудитория не найдена.",
        )

    try:
        classroom = service.update_classroom(Classroom(classroom_id, request.name))
        response = ClassroomResponse.model_validate(classroom)
        unit_of_work.commit()
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return response


@router.delete(
    "/{classroom_id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить аудиторию",
    description=("Удаляет аудиторию, если она не используется в расписании."),
    responses=api_responses(204, 404, 409, 422),
)
def delete_classroom(
    classroom_id: ClassroomId,
    service: CatalogServiceDep,
    unit_of_work: UnitOfWorkDep,
) -> Response:
    """Удаляет аудиторию."""
    if service.get_classroom_by_id(classroom_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Аудитория не найдена.",
        )

    try:
        service.delete_classroom(classroom_id)
        unit_of_work.commit()
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)
