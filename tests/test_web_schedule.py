from api_test_base import ApiTestBase


class WebScheduleTests(ApiTestBase):
    """Проверяет веб-интерфейс управления расписанием."""

    def setUp(self) -> None:
        super().setUp()

        catalog_data = [
            ("/teachers", {"id": 1, "full_name": "Иванов"}),
            ("/teachers", {"id": 2, "full_name": "Петров"}),
            ("/groups", {"id": 1, "name": "ИВТ-261"}),
            ("/groups", {"id": 2, "name": "ИВТ-262"}),
            ("/subjects", {"id": 1, "name": "Математика"}),
            ("/classrooms", {"id": 1, "name": "Б-305"}),
            ("/classrooms", {"id": 2, "name": "Б-306"}),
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

    def create_lesson(self, **changes) -> None:
        """Создаёт занятие через REST API."""
        response = self.client.post(
            "/lessons",
            json={**self.lesson_data, **changes},
        )

        self.assertEqual(response.status_code, 201)

    def test_schedule_form(self) -> None:
        """Проверяет форму и данные справочников."""
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn('id="lesson-form"', response.text)
        self.assertIn('id="filter-form"', response.text)
        self.assertIn("Иванов", response.text)
        self.assertIn("ИВТ-261", response.text)
        self.assertIn("Математика", response.text)
        self.assertIn("Б-305", response.text)
        self.assertIn("Понедельник", response.text)
        self.assertNotIn(
            "Для добавления занятий необходимо заполнить",
            response.text,
        )

    def test_missing_catalog_data(self) -> None:
        """Проверяет предупреждение о незаполненном справочнике."""
        response = self.client.delete("/subjects/1")
        self.assertEqual(response.status_code, 204)

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "Для добавления занятий необходимо заполнить",
            response.text,
        )

    def test_combined_schedule_filters(self) -> None:
        """Проверяет одновременное применение нескольких фильтров."""
        self.create_lesson()

        self.create_lesson(
            id=2,
            group_id=2,
            start_time="11:00:00",
            end_time="12:30:00",
        )

        self.create_lesson(
            id=3,
            teacher_id=2,
            day_of_week="Вторник",
        )

        response = self.client.get(
            "/",
            params={
                "teacher_id": 1,
                "group_id": 1,
                "classroom_id": 1,
                "day_of_week": "Понедельник",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('data-id="1"', response.text)
        self.assertNotIn('data-id="2"', response.text)
        self.assertNotIn('data-id="3"', response.text)
        self.assertIn("Найдено занятий: 1", response.text)

    def test_filters_without_matches(self) -> None:
        """Проверяет отображение пустого результата фильтрации."""
        self.create_lesson()

        response = self.client.get(
            "/",
            params={"teacher_id": 2},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("Занятия не найдены", response.text)
        self.assertNotIn('data-id="1"', response.text)

    def test_schedule_sorting(self) -> None:
        """Проверяет сортировку занятий по дням и времени."""
        self.create_lesson(
            id=1,
            day_of_week="Среда",
        )

        self.create_lesson(
            id=2,
            day_of_week="Понедельник",
            start_time="11:00:00",
            end_time="12:30:00",
        )

        self.create_lesson(
            id=3,
            day_of_week="Понедельник",
        )

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertLess(
            response.text.index('data-id="3"'),
            response.text.index('data-id="2"'),
        )
        self.assertLess(
            response.text.index('data-id="2"'),
            response.text.index('data-id="1"'),
        )

    def test_lesson_changes_are_reflected(self) -> None:
        """Проверяет отображение изменённых и удалённых занятий."""
        self.create_lesson()

        response = self.client.put(
            "/lessons/1",
            json={
                **self.lesson_data,
                "start_time": "11:00:00",
                "end_time": "12:30:00",
            },
        )
        self.assertEqual(response.status_code, 200)

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn('data-start="11:00:00"', response.text)
        self.assertIn('data-end="12:30:00"', response.text)

        response = self.client.delete("/lessons/1")
        self.assertEqual(response.status_code, 204)

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('data-id="1"', response.text)
        self.assertIn("Расписание пока пустое", response.text)

    def test_schedule_script(self) -> None:
        """Проверяет доступность JavaScript расписания."""
        response = self.client.get("/static/schedule.js")

        self.assertEqual(response.status_code, 200)
