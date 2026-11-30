from unittest.mock import patch

from api_test_base import ApiTestBase
from sqlalchemy.exc import IntegrityError, OperationalError

from schedule_planner.dtos.errors import ErrorResponse


class ErrorHandlerTests(ApiTestBase):
    """Проверяет единый формат ошибок приложения."""

    def assert_error(self, response, status_code: int) -> str:
        """Проверяет HTTP-код и схему ответа."""
        self.assertEqual(response.status_code, status_code)

        data = response.json()

        self.assertEqual(set(data), {"detail"})

        error = ErrorResponse.model_validate(data)

        self.assertTrue(error.detail.strip())

        return error.detail

    def test_http_errors(self) -> None:
        """Проверяет ожидаемые ошибки 400, 404 и 409."""
        teacher = {"id": 1, "full_name": "Иванов"}

        response = self.client.post("/teachers", json=teacher)
        self.assertEqual(response.status_code, 201)

        self.assert_error(
            self.client.put(
                "/teachers/1",
                json={"id": 2, "full_name": "Иванов"},
            ),
            400,
        )

        self.assert_error(
            self.client.get("/teachers/999"),
            404,
        )

        self.assert_error(
            self.client.post("/teachers", json=teacher),
            409,
        )

    def test_validation_errors(self) -> None:
        """Проверяет сообщения об ошибках отдельных полей."""
        response = self.client.post(
            "/teachers",
            json={"id": 0, "full_name": ""},
        )

        detail = self.assert_error(response, 422)

        self.assertIn("Идентификатор", detail)
        self.assertIn("ФИО преподавателя", detail)

        response = self.client.get("/lessons?teacher_id=abc")

        detail = self.assert_error(response, 422)

        self.assertIn("Идентификатор преподавателя", detail)
        self.assertIn("целое число", detail)

    def test_invalid_json(self) -> None:
        """Проверяет обработку синтаксически неверного JSON."""
        response = self.client.post(
            "/teachers",
            content='{"id":',
            headers={"Content-Type": "application/json"},
        )

        detail = self.assert_error(response, 422)

        self.assertIn("JSON", detail)

    def test_unknown_route_and_method(self) -> None:
        """Проверяет ошибки маршрутизации и сохранение заголовков."""
        response = self.client.get("/unknown-route")
        self.assert_error(response, 404)

        response = self.client.post("/health")
        self.assert_error(response, 405)

        self.assertIn("GET", response.headers["allow"])

    def test_database_unavailable(self) -> None:
        """Проверяет обработку недоступности базы данных."""
        error = OperationalError(
            "SELECT",
            {},
            RuntimeError("Internal database details"),
        )

        with (
            patch(
                "sqlalchemy.orm.Session.scalars",
                side_effect=error,
            ),
            self.assertLogs(
                "schedule_planner.error_handlers",
                level="WARNING",
            ),
        ):
            response = self.client.get("/lessons")

        detail = self.assert_error(response, 503)

        self.assertIn("База данных временно недоступна", detail)
        self.assertNotIn("Internal database details", detail)

        response = self.client.get("/lessons")

        self.assertEqual(response.status_code, 200)

    def test_commit_integrity_error(self) -> None:
        """Проверяет обработку ошибки при подтверждении транзакции."""
        error = IntegrityError(
            "INSERT",
            {},
            RuntimeError("Internal database details"),
        )

        with patch(
            "sqlalchemy.orm.Session.commit",
            side_effect=error,
        ):
            response = self.client.post(
                "/teachers",
                json={"id": 1, "full_name": "Иванов"},
            )

        detail = self.assert_error(response, 409)

        self.assertNotIn("Internal database details", detail)

        saved = self.client.get("/teachers/1")

        self.assertEqual(saved.status_code, 404)

    def test_openapi_error_contract(self) -> None:
        """Проверяет соответствие документации формату ошибок."""
        response = self.client.get("/openapi.json")

        self.assertEqual(response.status_code, 200)

        paths = response.json()["paths"]

        for path, operations in paths.items():
            for method, operation in operations.items():
                with self.subTest(path=path, method=method):
                    responses = operation["responses"]

                    if path != "/health":
                        self.assertIn("503", responses)
                    else:
                        self.assertNotIn("503", responses)

                    for code in ("400", "404", "409", "422", "503"):
                        if code not in responses:
                            continue

                        schema = responses[code]["content"]["application/json"][
                            "schema"
                        ]

                        self.assertEqual(
                            schema["$ref"],
                            "#/components/schemas/ErrorResponse",
                        )
