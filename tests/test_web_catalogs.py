from api_test_base import ApiTestBase


class WebCatalogTests(ApiTestBase):
    """Проверяет страницы управления справочниками."""

    def test_default_catalog_page(self) -> None:
        """Проверяет открытие справочника преподавателей."""
        response = self.client.get("/ui/catalogs")

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])
        self.assertIn("Преподаватели", response.text)
        self.assertIn("Справочник пока пуст", response.text)
        self.assertIn('data-endpoint="/teachers"', response.text)

    def test_catalog_crud_is_reflected_on_page(self) -> None:
        """Проверяет отображение изменений во всех справочниках."""
        catalogs = [
            ("teachers", "full_name", "Иванов", "Петров"),
            ("groups", "name", "ИВТ-261", "ИВТ-262"),
            ("subjects", "name", "Математика", "Физика"),
            ("classrooms", "name", "Б-305", "Б-306"),
        ]

        for catalog, field, old_value, new_value in catalogs:
            with self.subTest(catalog=catalog):
                page = f"/ui/catalogs?catalog={catalog}"
                endpoint = f"/{catalog}"

                response = self.client.post(
                    endpoint,
                    json={"id": 1, field: old_value},
                )
                self.assertEqual(response.status_code, 201)

                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                self.assertIn(old_value, response.text)
                self.assertNotIn("Справочник пока пуст", response.text)

                response = self.client.put(
                    f"{endpoint}/1",
                    json={"id": 1, field: new_value},
                )
                self.assertEqual(response.status_code, 200)

                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                self.assertIn(new_value, response.text)
                self.assertNotIn(old_value, response.text)

                response = self.client.delete(f"{endpoint}/1")
                self.assertEqual(response.status_code, 204)

                response = self.client.get(page)
                self.assertEqual(response.status_code, 200)
                self.assertNotIn(new_value, response.text)
                self.assertIn("Справочник пока пуст", response.text)

    def test_catalog_tabs(self) -> None:
        """Проверяет наличие вкладок всех справочников."""
        response = self.client.get("/ui/catalogs")

        self.assertEqual(response.status_code, 200)

        for catalog in ("teachers", "groups", "subjects", "classrooms"):
            with self.subTest(catalog=catalog):
                self.assertIn(
                    f"/ui/catalogs?catalog={catalog}",
                    response.text,
                )

    def test_unknown_catalog(self) -> None:
        """Проверяет обработку неизвестного справочника."""
        response = self.client.get(
            "/ui/catalogs?catalog=unknown",
        )

        self.assertEqual(response.status_code, 404)

    def test_catalog_static_files(self) -> None:
        """Проверяет доступность файлов интерфейса."""
        for path in (
            "/static/controls.css",
            "/static/api.js",
            "/static/catalogs.js",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
