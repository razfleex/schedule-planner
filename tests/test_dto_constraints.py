import unittest

from pydantic import ValidationError

from schedule_planner.dtos.requests import (
    MAX_IDENTIFIER,
    ClassroomRequest,
    GroupRequest,
    LessonRequest,
    SubjectRequest,
    TeacherRequest,
)


class DTOConstraintTests(unittest.TestCase):
    """Проверяет дополнительные ограничения входящих DTO."""

    def test_catalog_identifier_boundaries(self) -> None:
        models = (
            (TeacherRequest, {"full_name": "Иванов"}),
            (GroupRequest, {"name": "ИВТ-261"}),
            (SubjectRequest, {"name": "Математика"}),
            (ClassroomRequest, {"name": "305"}),
        )

        for model, fields in models:
            for identifier in (1, MAX_IDENTIFIER):
                with self.subTest(
                    model=model.__name__,
                    id=identifier,
                ):
                    result = model.model_validate(
                        {"id": identifier, **fields},
                    )

                    self.assertEqual(result.id, identifier)

            for identifier in (0, MAX_IDENTIFIER + 1):
                with (
                    self.subTest(
                        model=model.__name__,
                        id=identifier,
                    ),
                    self.assertRaises(ValidationError),
                ):
                    model.model_validate(
                        {"id": identifier, **fields},
                    )

    def test_lesson_identifier_boundaries(self) -> None:
        data = {
            "id": 1,
            "teacher_id": 1,
            "group_id": 1,
            "subject_id": 1,
            "classroom_id": 1,
            "day_of_week": "Понедельник",
            "start_time": "09:00:00",
            "end_time": "10:30:00",
        }

        fields = (
            "id",
            "teacher_id",
            "group_id",
            "subject_id",
            "classroom_id",
        )

        for field in fields:
            with self.subTest(field=field):
                lesson = LessonRequest.model_validate(
                    {**data, field: MAX_IDENTIFIER},
                )

                self.assertEqual(
                    getattr(lesson, field),
                    MAX_IDENTIFIER,
                )

            with (
                self.subTest(field=field),
                self.assertRaises(ValidationError),
            ):
                LessonRequest.model_validate(
                    {**data, field: MAX_IDENTIFIER + 1},
                )


if __name__ == "__main__":
    unittest.main()
