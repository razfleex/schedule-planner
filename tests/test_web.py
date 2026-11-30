from api_test_base import ApiTestBase


class WebTests(ApiTestBase):
    """Проверяет работу веб-интерфейса."""

    def test_empty_schedule_page(self) -> None:
        """Проверяет отображение пустого расписания."""
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])
        self.assertIn("Учебное расписание", response.text)
        self.assertIn("Расписание пока пустое", response.text)

    def test_schedule_page_with_lesson(self) -> None:
        """Проверяет отображение сохранённого учебного занятия."""
        catalog_data = [
            ("/teachers", {"id": 1, "full_name": "Иванов"}),
            ("/groups", {"id": 1, "name": "ИВТ-261"}),
            ("/subjects", {"id": 1, "name": "Математика"}),
            ("/classrooms", {"id": 1, "name": "Б-305"}),
        ]

        for path, data in catalog_data:
            response = self.client.post(path, json=data)
            self.assertEqual(response.status_code, 201)

        response = self.client.post(
            "/lessons",
            json={
                "id": 1,
                "teacher_id": 1,
                "group_id": 1,
                "subject_id": 1,
                "classroom_id": 1,
                "day_of_week": "Понедельник",
                "start_time": "09:00:00",
                "end_time": "10:30:00",
            },
        )

        self.assertEqual(response.status_code, 201)

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Иванов", response.text)
        self.assertIn("ИВТ-261", response.text)
        self.assertIn("Математика", response.text)
        self.assertIn("Б-305", response.text)
        self.assertIn("Понедельник", response.text)
        self.assertIn("09:00", response.text)
        self.assertIn("10:30", response.text)
        self.assertNotIn("Расписание пока пустое", response.text)

    def test_stylesheet(self) -> None:
        """Проверяет доступность таблицы стилей."""
        response = self.client.get("/static/styles.css")

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/css", response.headers["content-type"])
