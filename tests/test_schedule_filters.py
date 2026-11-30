import unittest
from datetime import time

from schedule_planner.conflicts import LessonConflictChain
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


class ScheduleFilterTests(unittest.TestCase):
    """Проверяет комбинированную фильтрацию расписания."""

    def setUp(self) -> None:
        self.service = ScheduleService(
            InMemoryLessonRepository(),
            LessonConflictChain(),
        )

        teacher = Teacher(1, "Иванов")
        other_teacher = Teacher(2, "Петров")
        group = Group(1, "ИВТ-261")
        other_group = Group(2, "ИВТ-262")
        subject = Subject(1, "Программная инженерия")
        classroom = Classroom(1, "305")
        other_classroom = Classroom(2, "306")

        self.first = Lesson(
            id=1,
            teacher=teacher,
            group=group,
            subject=subject,
            classroom=classroom,
            day_of_week=Weekday.MONDAY,
            start_time=time(9, 0),
            end_time=time(10, 30),
        )

        self.second = Lesson(
            id=2,
            teacher=teacher,
            group=other_group,
            subject=subject,
            classroom=other_classroom,
            day_of_week=Weekday.MONDAY,
            start_time=time(11, 0),
            end_time=time(12, 30),
        )

        self.third = Lesson(
            id=3,
            teacher=other_teacher,
            group=group,
            subject=subject,
            classroom=classroom,
            day_of_week=Weekday.TUESDAY,
            start_time=time(9, 0),
            end_time=time(10, 30),
        )

        for lesson in (self.first, self.second, self.third):
            self.service.create_lesson(lesson)

    def test_filter_without_parameters(self) -> None:
        """Без фильтров возвращаются все занятия."""
        self.assertEqual(
            self.service.filter_lessons(),
            [self.first, self.second, self.third],
        )

    def test_combined_filters(self) -> None:
        """Занятие должно соответствовать всем указанным фильтрам."""
        self.assertEqual(
            self.service.filter_lessons(
                teacher_id=1,
                group_id=1,
                classroom_id=1,
                day_of_week=Weekday.MONDAY,
            ),
            [self.first],
        )

    def test_combined_filters_without_matches(self) -> None:
        """Несовместимые фильтры возвращают пустой список."""
        self.assertEqual(
            self.service.filter_lessons(
                teacher_id=1,
                group_id=1,
                day_of_week=Weekday.TUESDAY,
            ),
            [],
        )


if __name__ == "__main__":
    unittest.main()
