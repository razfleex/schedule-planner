import unittest
from dataclasses import replace
from datetime import time

from api_test_base import ApiTestBase

from schedule_planner.conflicts import (
    LessonConflictChain,
    ScheduleConflictError,
)
from schedule_planner.lesson_repository import InMemoryLessonRepository
from schedule_planner.models import (
    Classroom,
    Group,
    Lesson,
    Subject,
    Teacher,
    Weekday,
)
from schedule_planner.schedule_service import ScheduleService


class BoundaryConditionTests(unittest.TestCase):
    """Проверяет пограничные условия предметной области."""

    def setUp(self) -> None:
        """Создаёт исходные данные для тестирования."""
        self.lesson = Lesson(
            id=1,
            teacher=Teacher(1, "Иванов"),
            group=Group(1, "ИВТ-261"),
            subject=Subject(1, "Математика"),
            classroom=Classroom(1, "305"),
            day_of_week=Weekday.MONDAY,
            start_time=time(9, 0),
            end_time=time(10, 30),
        )

        self.checker = LessonConflictChain()

    def test_entity_id_lower_boundary(self) -> None:
        """Проверяет нижнюю границу идентификаторов."""
        entities = (
            self.lesson.teacher,
            self.lesson.group,
            self.lesson.subject,
            self.lesson.classroom,
            self.lesson,
        )

        for entity in entities:
            with self.subTest(entity=type(entity).__name__, id=1):
                self.assertEqual(replace(entity, id=1).id, 1)

            for invalid_id in (0, -1):
                with (
                    self.subTest(
                        entity=type(entity).__name__,
                        id=invalid_id,
                    ),
                    self.assertRaises(ValueError),
                ):
                    replace(entity, id=invalid_id)

    def test_catalog_name_boundaries(self) -> None:
        """Проверяет пустые и минимальные текстовые значения."""
        entity_types = (
            Teacher,
            Group,
            Subject,
            Classroom,
        )

        for entity_type in entity_types:
            for invalid_name in ("", " ", "\t\n"):
                with (
                    self.subTest(
                        entity=entity_type.__name__,
                        name=invalid_name,
                    ),
                    self.assertRaises(ValueError),
                ):
                    entity_type(1, invalid_name)

            with self.subTest(entity=entity_type.__name__):
                self.assertEqual(
                    entity_type(1, " А "),
                    entity_type(1, "А"),
                )

    def test_day_time_boundaries(self) -> None:
        """Проверяет границы суток и минимальный интервал."""
        intervals = (
            (time.min, time.max),
            (time.min, time(0, 0, 0, 1)),
            (time(23, 59, 59, 999998), time.max),
        )

        for start, end in intervals:
            with self.subTest(start=start, end=end):
                lesson = replace(
                    self.lesson,
                    start_time=start,
                    end_time=end,
                )

                self.assertEqual(lesson.start_time, start)
                self.assertEqual(lesson.end_time, end)

    def test_adjacent_intervals(self) -> None:
        """Проверяет соседние занятия с обеих сторон интервала."""
        intervals = (
            (time(8, 0), time(9, 0)),
            (time(10, 30), time(11, 30)),
        )

        for start, end in intervals:
            with self.subTest(start=start, end=end):
                candidate = replace(
                    self.lesson,
                    id=2,
                    start_time=start,
                    end_time=end,
                )

                self.checker.check(candidate, [self.lesson])

    def test_minimal_overlap_is_rejected(self) -> None:
        """Проверяет конфликт при пересечении на микросекунду."""
        intervals = (
            (time(8, 0), time(9, 0, 0, 1)),
            (time(10, 29, 59, 999999), time(11, 30)),
        )

        for start, end in intervals:
            candidate = replace(
                self.lesson,
                id=2,
                start_time=start,
                end_time=end,
            )

            with (
                self.subTest(start=start, end=end),
                self.assertRaisesRegex(
                    ScheduleConflictError,
                    "Конфликт преподавателя",
                ),
            ):
                self.checker.check(candidate, [self.lesson])

    def test_conflict_chain_accepts_iterator(self) -> None:
        """Проверяет передачу итератора между обработчиками."""
        candidate = replace(
            self.lesson,
            id=2,
            teacher=Teacher(2, "Петров"),
            group=Group(2, "ИВТ-262"),
        )

        existing_lessons = iter([self.lesson])

        with self.assertRaisesRegex(
            ScheduleConflictError,
            "Конфликт аудитории",
        ):
            self.checker.check(candidate, existing_lessons)

    def test_empty_schedule_filters(self) -> None:
        """Проверяет фильтрацию полностью пустого расписания."""
        service = ScheduleService(
            InMemoryLessonRepository(),
            LessonConflictChain(),
        )

        filters = (
            {},
            {"teacher_id": 1},
            {"group_id": 1},
            {"classroom_id": 1},
            {"day_of_week": Weekday.MONDAY},
            {
                "teacher_id": 1,
                "group_id": 1,
                "classroom_id": 1,
                "day_of_week": Weekday.MONDAY,
            },
        )

        for params in filters:
            with self.subTest(params=params):
                self.assertEqual(
                    service.filter_lessons(**params),
                    [],
                )


class ApiBoundaryTests(ApiTestBase):
    """Проверяет граничные значения при взаимодействии с API."""

    def test_supported_identifier_boundaries(self) -> None:
        """Проверяет минимальный и максимальный ID веб-формы."""
        identifiers = (1, 9007199254740991)

        for identifier in identifiers:
            with self.subTest(id=identifier):
                data = {
                    "id": identifier,
                    "full_name": "Иванов",
                }

                response = self.client.post(
                    "/teachers",
                    json=data,
                )

                self.assertEqual(response.status_code, 201)
                self.assertEqual(response.json(), data)

                saved = self.client.get(
                    f"/teachers/{identifier}",
                )

                self.assertEqual(saved.status_code, 200)
                self.assertEqual(saved.json(), data)


if __name__ == "__main__":
    unittest.main()
