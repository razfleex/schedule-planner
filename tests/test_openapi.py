from api_test_base import ApiTestBase

from schedule_planner.dtos.requests import MAX_IDENTIFIER


class OpenAPITests(ApiTestBase):
    """Проверяет документацию и ограничения REST API."""

    def test_openapi_operations(self) -> None:
        response = self.client.get("/openapi.json")

        self.assertEqual(response.status_code, 200)

        paths = response.json()["paths"]

        resources = {
            "teachers": "teacher_id",
            "groups": "group_id",
            "subjects": "subject_id",
            "classrooms": "classroom_id",
            "lessons": "lesson_id",
        }

        for resource, identifier in resources.items():
            collection_path = f"/{resource}"
            item_path = f"/{resource}/{{{identifier}}}"

            list_codes = {"200"}
            create_codes = {"201", "409", "422"}

            if resource == "lessons":
                list_codes.add("422")
                create_codes.add("404")

            operations = (
                (collection_path, "get", list_codes),
                (collection_path, "post", create_codes),
                (item_path, "get", {"200", "404", "422"}),
                (
                    item_path,
                    "put",
                    {"200", "400", "404", "409", "422"},
                ),
                (item_path, "delete", {"204", "404", "409", "422"}),
            )

            for path, method, codes in operations:
                with self.subTest(path=path, method=method):
                    operation = paths[path][method]

                    self.assertTrue(operation["summary"])
                    self.assertTrue(operation["description"])
                    self.assertTrue(operation["tags"])

                    self.assertTrue(
                        codes.issubset(operation["responses"]),
                    )

        health = paths["/health"]["get"]

        self.assertTrue(health["summary"])
        self.assertTrue(health["description"])
        self.assertIn("200", health["responses"])

        self.assertNotIn("/", paths)
        self.assertNotIn("/ui/catalogs", paths)

    def test_dto_field_documentation(self) -> None:
        response = self.client.get("/openapi.json")
        schemas = response.json()["components"]["schemas"]

        models = (
            "TeacherRequest",
            "GroupRequest",
            "SubjectRequest",
            "ClassroomRequest",
            "LessonRequest",
            "TeacherResponse",
            "GroupResponse",
            "SubjectResponse",
            "ClassroomResponse",
            "LessonResponse",
            "HealthResponse",
        )

        for model in models:
            for field, schema in schemas[model]["properties"].items():
                with self.subTest(model=model, field=field):
                    self.assertTrue(schema["description"])
                    self.assertTrue(schema["examples"])

        identifier = schemas["TeacherRequest"]["properties"]["id"]

        self.assertEqual(identifier["minimum"], 1)
        self.assertEqual(
            identifier["maximum"],
            MAX_IDENTIFIER,
        )

    def test_error_response_schemas(self) -> None:
        response = self.client.get("/openapi.json")
        document = response.json()

        responses = document["paths"]["/teachers/{teacher_id}"]["put"]["responses"]

        for code in ("400", "404", "409"):
            with self.subTest(code=code):
                schema = responses[code]["content"]["application/json"]["schema"]

                self.assertEqual(
                    schema["$ref"],
                    "#/components/schemas/ErrorResponse",
                )

        validation_schema = responses["422"]["content"]["application/json"]["schema"]

        self.assertEqual(
            validation_schema["$ref"],
            "#/components/schemas/ValidationErrorResponse",
        )

    def test_invalid_identifier_boundaries(self) -> None:
        identifier = MAX_IDENTIFIER + 1

        paths = (
            f"/teachers/{identifier}",
            f"/groups/{identifier}",
            f"/subjects/{identifier}",
            f"/classrooms/{identifier}",
            f"/lessons/{identifier}",
            f"/lessons?teacher_id={identifier}",
            f"/?teacher_id={identifier}",
        )

        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 422)

    def test_swagger_ui(self) -> None:
        response = self.client.get("/docs")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Swagger UI", response.text)
