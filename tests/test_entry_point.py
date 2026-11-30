import unittest
from unittest.mock import patch

from sqlalchemy import create_engine, inspect, text

from schedule_planner import initialize_database, main
from schedule_planner.database.connection import SessionLocal


class EntryPointTests(unittest.TestCase):
    """Проверяет единую точку входа приложения."""

    def test_default_web_startup(self) -> None:
        """Проверяет запуск веб-сервера после миграций."""
        with (
            patch("schedule_planner.initialize_database") as migrate,
            patch("schedule_planner.uvicorn.run") as run,
            patch("schedule_planner.build_role_cli") as build_cli,
        ):
            run.side_effect = lambda *args, **kwargs: migrate.assert_called_once_with()

            main([])

            migrate.assert_called_once_with()
            run.assert_called_once_with(
                "schedule_planner.api:app",
                host="127.0.0.1",
                port=8000,
            )
            build_cli.assert_not_called()

    def test_cli_startup(self) -> None:
        """Проверяет запуск консольного режима после миграций."""
        with (
            patch("schedule_planner.initialize_database") as migrate,
            patch("schedule_planner.uvicorn.run") as run,
            patch("schedule_planner.build_role_cli") as build_cli,
        ):
            build_cli.side_effect = None
            build_cli.return_value.run.side_effect = lambda: (
                migrate.assert_called_once_with()
            )

            main(["--cli"])

            migrate.assert_called_once_with()
            build_cli.assert_called_once_with(
                session_factory=SessionLocal,
            )
            build_cli.return_value.run.assert_called_once_with()
            run.assert_not_called()

    def test_startup_stops_after_migration_failure(self) -> None:
        """Проверяет остановку запуска при ошибке миграции."""
        with (
            patch(
                "schedule_planner.initialize_database",
                side_effect=RuntimeError("Ошибка миграции"),
            ),
            patch("schedule_planner.uvicorn.run") as run,
            patch("schedule_planner.build_role_cli") as build_cli,
        ):
            for arguments in ([], ["--cli"]):
                with (
                    self.subTest(arguments=arguments),
                    self.assertRaises(RuntimeError),
                ):
                    main(arguments)

            run.assert_not_called()
            build_cli.assert_not_called()

    def test_database_initialization(self) -> None:
        """Проверяет создание БД и сохранение данных при повторном запуске."""
        engine = create_engine("sqlite:///:memory:")

        try:
            with patch(
                "schedule_planner.database.connection.engine",
                engine,
            ):
                initialize_database()

                tables = set(inspect(engine).get_table_names())

                self.assertTrue(
                    {
                        "teachers",
                        "groups",
                        "subjects",
                        "classrooms",
                        "lessons",
                        "alembic_version",
                    }.issubset(tables)
                )

                with engine.begin() as connection:
                    connection.execute(
                        text(
                            "INSERT INTO teachers (id, full_name) VALUES (1, 'Иванов')"
                        )
                    )

                initialize_database()

                with engine.connect() as connection:
                    teacher = connection.execute(
                        text("SELECT full_name FROM teachers WHERE id = 1")
                    ).scalar_one()

                self.assertEqual(teacher, "Иванов")
        finally:
            engine.dispose()

    def test_custom_web_host(self) -> None:
        """Проверяет запуск сервера с адресом для Docker."""
        with (
            patch("schedule_planner.initialize_database") as migrate,
            patch("schedule_planner.uvicorn.run") as run,
            patch("schedule_planner.build_role_cli") as build_cli,
        ):
            main(["--host", "0.0.0.0"])

            migrate.assert_called_once_with()

            run.assert_called_once_with(
                "schedule_planner.api:app",
                host="0.0.0.0",
                port=8000,
            )

            build_cli.assert_not_called()
