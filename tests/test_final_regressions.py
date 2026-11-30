from dataclasses import replace
from datetime import UTC, time

from api_test_base import ApiTestBase

from schedule_planner.database.lesson_model import LessonORM
from schedule_planner.database.lesson_repository import (
    SqlAlchemyLessonRepository,
)
from schedule_planner.database.unit_of_work import SqlAlchemyUnitOfWork
from schedule_planner.models import (
    Classroom,
    Group,
    Lesson,
    Subject,
    Teacher,
    Weekday,
)


class FinalRegressionTests(ApiTestBase):
    """Проверяет исправления заключительного этапа разработки."""

    def setUp(self) -> None:
        super().setUp()

        catalog_data = [
            ("/teachers", {"id": 1, "full_name": "Иванов"}),
            ("/teachers", {"id": 2, "full_name": "Петров"}),
            ("/groups", {"id": 1, "name": "ИВТ-261"}),
            ("/subjects", {"id": 1, "name": "Математика"}),
            ("/classrooms", {"id": 1, "name": "305"}),
        ]

        for path, data in catalog_data:
            response = self.client.post(path, json=data)
            self.assertEqual(response.status_code, 201)

        self.lesson_data = {
            "id": 1,
            "teacher_id": 1,
            "group_id": 1,
            "subject_id": 1,
            "classroom_id": 1,
            "day_of_week": "Понедельник",
            "start_time": "09:00:00",
            "end_time": "10:30:00",
        }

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

        response = self.client.post(
            "/lessons",
            json=self.lesson_data,
        )
        self.assertEqual(response.status_code, 201)

    def test_schedule_filter_navigation(self) -> None:
        """Проверяет наличие якоря для результатов фильтрации."""
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn('id="schedule-results"', response.text)
        self.assertIn('href="/#schedule-results"', response.text)

        script = self.client.get("/static/schedule.js")

        self.assertEqual(script.status_code, 200)
        self.assertIn("`/?${query}#schedule-results`", script.text)
        self.assertIn('"/#schedule-results"', script.text)

    def test_api_rejects_timezone_aware_time(self) -> None:
        """Проверяет отклонение времени с часовым поясом."""
        invalid_times = [
            {
                "start_time": "09:00:00+03:00",
            },
            {
                "end_time": "10:30:00Z",
            },
            {
                "start_time": "09:00:00+03:00",
                "end_time": "10:30:00+03:00",
            },
        ]

        for changes in invalid_times:
            with self.subTest(changes=changes):
                response = self.client.post(
                    "/lessons",
                    json={
                        **self.lesson_data,
                        **changes,
                        "id": 2,
                    },
                )

                self.assertEqual(response.status_code, 422)
                self.assertIn(
                    "без часового пояса",
                    response.json()["detail"][0]["msg"],
                )

                response = self.client.put(
                    "/lessons/1",
                    json={
                        **self.lesson_data,
                        **changes,
                    },
                )

                self.assertEqual(response.status_code, 422)

        saved = self.client.get("/lessons")

        self.assertEqual(len(saved.json()), 1)
        self.assertEqual(
            saved.json()[0]["start_time"],
            "09:00:00",
        )
        self.assertEqual(
            saved.json()[0]["end_time"],
            "10:30:00",
        )

    def test_domain_rejects_timezone_aware_time(self) -> None:
        """Проверяет валидацию времени в доменной модели."""
        invalid_times = [
            {"start_time": time(9, 0, tzinfo=UTC)},
            {"end_time": time(10, 30, tzinfo=UTC)},
            {
                "start_time": time(9, 0, tzinfo=UTC),
                "end_time": time(10, 30, tzinfo=UTC),
            },
        ]

        for changes in invalid_times:
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(
                    ValueError,
                    "без часового пояса",
                ),
            ):
                replace(self.lesson, **changes)

    def test_updated_relationships_are_reloaded(self) -> None:
        """Проверяет обновление связей внутри общей сессии."""
        with SqlAlchemyUnitOfWork(self.session_factory) as uow:
            repository = SqlAlchemyLessonRepository(uow.session)

            stored = uow.session.get(LessonORM, 1)
            self.assertIsNotNone(stored)

            self.assertEqual(
                repository.get_by_id(1),
                self.lesson,
            )
            self.assertEqual(stored.teacher.id, 1)

            updated = replace(
                self.lesson,
                teacher=Teacher(2, "Петров"),
            )

            repository.update(updated)

            self.assertEqual(
                repository.get_by_id(1),
                updated,
            )
            self.assertEqual(
                repository.get_all(),
                [updated],
            )

            uow.commit()

        repository = SqlAlchemyLessonRepository(
            self.session_factory,
        )

        self.assertEqual(
            repository.get_by_id(1),
            updated,
        )

    def test_failed_flush_is_handled_by_unit_of_work(self) -> None:
        """Проверяет управление откатом общей транзакции."""
        with SqlAlchemyUnitOfWork(self.session_factory) as uow:
            repository = SqlAlchemyLessonRepository(uow.session)

            repository.add(
                replace(self.lesson, id=2),
            )

            invalid_lesson = replace(
                self.lesson,
                id=3,
                teacher=Teacher(999, "Неизвестный"),
            )

            with self.assertRaises(ValueError):
                repository.add(invalid_lesson)

            self.assertFalse(uow.session.is_active)

            uow.rollback()

            self.assertTrue(uow.session.is_active)
            self.assertIsNone(repository.get_by_id(2))
            self.assertIsNone(repository.get_by_id(3))
            self.assertEqual(
                repository.get_by_id(1),
                self.lesson,
            )
