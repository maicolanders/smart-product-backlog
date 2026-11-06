# Backend API (FastAPI + uv) — build context: RAÍZ del repo (docker compose y
# Railway construyen desde ahí con `-f api/Dockerfile`).
FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir uv

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1

# Instala dependencias primero (capa cacheable independiente del código fuente)
COPY api/pyproject.toml api/uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

COPY api/ .
RUN uv sync --frozen --no-dev

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
    CMD curl -f http://localhost:${PORT:-8000}/api/v1/health || exit 1

# Mismo arranque que en Railway: migraciones + FastAPI en $PORT (8000 por defecto).
CMD ["sh", "start.sh"]
