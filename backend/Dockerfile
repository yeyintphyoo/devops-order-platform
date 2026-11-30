FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app:/app/backend

WORKDIR /app

RUN useradd --create-home --uid 10001 appuser

COPY backend/requirements.txt ./requirements.txt

RUN python -m pip install --no-cache-dir \
    -r requirements.txt

# Application source
COPY --chown=10001:10001 backend/app/ ./backend/app/

# Database migration configuration
COPY --chown=10001:10001 alembic.ini ./alembic.ini
COPY --chown=10001:10001 alembic/ ./alembic/

USER 10001:10001

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
