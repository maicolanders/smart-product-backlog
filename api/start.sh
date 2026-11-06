#!/bin/sh
# Arranque del backend en Railway (y en Docker): aplica las migraciones y
# levanta FastAPI en el puerto que asigna la plataforma.
set -eu

# Railway Postgres expone DATABASE_URL como postgres:// o postgresql://;
# SQLAlchemy async (app y Alembic) necesita el driver asyncpg.
if [ -n "${DATABASE_URL:-}" ]; then
  case "$DATABASE_URL" in
    postgres://*) DATABASE_URL="postgresql+asyncpg://${DATABASE_URL#postgres://}" ;;
    postgresql://*) DATABASE_URL="postgresql+asyncpg://${DATABASE_URL#postgresql://}" ;;
  esac
  export DATABASE_URL
fi

# Sin estos secretos la API no debe arrancar (no hay valores por defecto seguros).
: "${DATABASE_URL:?Define DATABASE_URL (en Railway: referencia a la variable del servicio Postgres)}"
: "${JWT_SECRET_KEY:?Define JWT_SECRET_KEY}"
: "${AGENT_CONFIG_ENCRYPTION_KEY:?Define AGENT_CONFIG_ENCRYPTION_KEY}"

echo "Aplicando migraciones..."
uv run alembic upgrade head

echo "Iniciando API en el puerto ${PORT:-8000}..."
exec uv run fastapi run src/main.py --host 0.0.0.0 --port "${PORT:-8000}"
