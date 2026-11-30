import argparse
from pathlib import Path

import uvicorn
from alembic.config import Config

from alembic import command
from schedule_planner.application import build_role_cli
from schedule_planner.database.connection import SessionLocal

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def initialize_database() -> None:
    """Применяет все необходимые миграции базы данных."""
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    config.attributes["configure_logger"] = False

    command.upgrade(config, "head")


def main(argv: list[str] | None = None) -> None:
    """Инициализирует базу данных и запускает приложение."""
    parser = argparse.ArgumentParser(
        description="Schedule Planner — планирование учебных занятий.",
    )

    parser.add_argument(
        "--cli",
        action="store_true",
        help="Запустить консольный интерфейс вместо веб-интерфейса.",
    )

    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Адрес, на котором запускается веб-сервер.",
    )

    args = parser.parse_args(argv)

    initialize_database()

    if args.cli:
        build_role_cli(session_factory=SessionLocal).run()
    else:
        uvicorn.run(
            "schedule_planner.api:app",
            host=args.host,
            port=8000,
        )
