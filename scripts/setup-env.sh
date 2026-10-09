#!/usr/bin/env sh
# Prepara los archivos de entorno antes de ejecutar el proyecto:
#   1. .env (raíz)  -> lo usa docker compose.
#   2. api/.env     -> lo usa la API corriendo fuera de Docker
#                      (cd api && uv run fastapi dev src/main.py).
# Genera los secretos que falten o sigan con el placeholder (changeme-*) y
# respeta los valores reales ya existentes. Es idempotente.
set -e

cd "$(dirname "$0")/.."

# Lee el valor de una variable. $1=archivo $2=variable
read_var() {
    sed -n "s/^$2=//p" "$1" | head -1
}

# Escribe la variable solo si está ausente, vacía o en changeme-*.
# $1=archivo $2=variable $3=valor
ensure_var() {
    file=$1
    var=$2
    value=$3
    case "$(read_var "$file" "$var")" in
        "" | changeme*)
            if grep -q "^${var}=" "$file"; then
                tmp=$(mktemp)
                awk -v v="$var" -v val="$value" \
                    '{ if (index($0, v "=") == 1) print v "=" val; else print }' "$file" > "$tmp"
                mv "$tmp" "$file"
            else
                printf '%s=%s\n' "$var" "$value" >> "$file"
            fi
            echo "✔ ${file}: ${var} definido"
            ;;
        *)
            echo "• ${file}: ${var} ya tiene valor, se conserva"
            ;;
    esac
}

# --- 1. .env de la raíz (docker compose) ---------------------------------
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✔ .env creado desde .env.example"
fi

ensure_var .env JWT_SECRET_KEY "$(openssl rand -hex 32)"
# Fernet exige 32 bytes en base64 url-safe (alfabeto -_ en vez de +/).
ensure_var .env AGENT_CONFIG_ENCRYPTION_KEY "$(openssl rand -base64 32 | tr '+/' '-_')"

# --- 2. api/.env (API fuera de Docker) -----------------------------------
# Hereda los secretos del .env raíz a propósito: con claves distintas, las
# api_key cifradas por el contenedor serían ilegibles al correr en local
# contra la misma base de datos.
jwt_secret=$(read_var .env JWT_SECRET_KEY)
fernet_key=$(read_var .env AGENT_CONFIG_ENCRYPTION_KEY)

if [ ! -f api/.env ]; then
    # Fuera de compose el host "database" no se resuelve: se usa localhost
    # contra el puerto publicado por el contenedor de Postgres.
    db_url=$(read_var .env DATABASE_URL | sed 's/@database:/@localhost:/')
    cat > api/.env <<INNER
# Generado por scripts/setup-env.sh — NO commitear (ya está en api/.gitignore).
# Uso: cd api && uv run fastapi dev src/main.py
# Requiere la base de datos arriba: docker compose up -d database

DATABASE_URL=${db_url:-postgresql+asyncpg://postgres:postgres_password@localhost:5432/smart_backlog_db}

JWT_SECRET_KEY=${jwt_secret}
JWT_ALGORITHM=$(read_var .env JWT_ALGORITHM)
JWT_EXPIRE_MINUTES=$(read_var .env JWT_EXPIRE_MINUTES)

CORS_ORIGINS=$(read_var .env CORS_ORIGINS)

# Ruta relativa a api/, no el volumen del contenedor.
STORAGE_ROOT=./storage
MAX_UPLOAD_SIZE_MB=$(read_var .env MAX_UPLOAD_SIZE_MB)

# Misma clave que el .env raíz: ver nota en scripts/setup-env.sh.
AGENT_CONFIG_ENCRYPTION_KEY=${fernet_key}

WHISPER_MODEL_SIZE=$(read_var .env WHISPER_MODEL_SIZE)
INNER
    echo "✔ api/.env creado (secretos heredados del .env raíz)"
else
    ensure_var api/.env JWT_SECRET_KEY "$jwt_secret"
    ensure_var api/.env AGENT_CONFIG_ENCRYPTION_KEY "$fernet_key"
    if [ "$(read_var api/.env AGENT_CONFIG_ENCRYPTION_KEY)" != "$fernet_key" ]; then
        echo "⚠ api/.env usa una AGENT_CONFIG_ENCRYPTION_KEY distinta a la del .env raíz:"
        echo "  lo cifrado desde Docker no será legible al correr la API en local."
    fi
fi
