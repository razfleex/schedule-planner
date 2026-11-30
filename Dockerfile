
FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PYTHON_DOWNLOADS=never \
    UV_NO_CACHE=1 \
    PATH="/app/.venv/bin:$PATH"

COPY pyproject.toml uv.lock README.md .python-version ./
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini ./

RUN uv sync --locked --no-dev

RUN groupadd --gid 10001 app \
    && useradd --uid 10001 --gid 10001 --create-home app \
    && mkdir -p /app/instance \
    && chown app:app /app/instance

USER app

EXPOSE 8000

CMD ["python", "src/main.py", "--host", "0.0.0.0"]
