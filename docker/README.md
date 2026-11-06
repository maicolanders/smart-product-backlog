# 🐳 Docker Service & Containerization (`docker`)

El módulo `docker` contiene la infraestructura de contenedores para compilar, empaquetar y ejecutar **Smart Product Backlog** en cualquier entorno (Desarrollo, Staging o Producción) de manera consistente e independiente del sistema operativo.

---

## 🛠️ Herramientas Utilizadas

- **Motor de Contenedores:** [Docker Engine / Docker Desktop](https://www.docker.com/)
- **Orquestación:** [Docker Compose](https://docs.docker.com/compose/)
- **Imágenes Base:** Node.js 20 Alpine (Frontend) & Python 3.12 Slim (Backend) & PostgreSQL 16 Alpine (Database)

---

## 📁 Estructura del Módulo Docker

`docker-compose.yml` y `.env.example` viven en la **raíz del repo** (no
dentro de `docker/`), porque `docker compose up` se ejecuta desde ahí según
`AGENTS.md`. Los Dockerfiles de la API y la web viven en la carpeta de cada
servicio (`api/Dockerfile`, `web/Dockerfile`), pero **todos se construyen con
la raíz del repo como contexto** (igual en Docker Compose y en Railway), por
eso el único `.dockerignore` es el de la raíz. `docker/` conserva el de
Postgres:

```text
smart-product-backlog/
├── docker-compose.yml   # Orquestación de los 3 servicios (raíz, no aquí)
├── .env.example         # Plantilla de variables de entorno (raíz, no aquí)
├── api/
│   ├── Dockerfile           # Backend (FastAPI + uv); arranca con start.sh
│   ├── start.sh             # Migraciones + FastAPI en $PORT (Docker y Railway)
│   └── railway.json         # Config de Railway del servicio API
├── web/
│   ├── Dockerfile           # Multi-stage para el Frontend (Next.js, output standalone)
│   └── railway.json         # Config de Railway del servicio web
└── docker/
    ├── Dockerfile.postgres  # Postgres 16 Alpine + auto-init con database/schemas/schema.sql
    └── README.md            # Documentación técnica de Docker (este archivo)
```

---

## 🏗️ Arquitectura de Servicios en Contenedores

Docker Compose coordina 3 servicios principales conectados mediante una red virtual aislada (`smart-backlog-network`):

```text
               +-----------------------------------+
               |          Navegador Web            |
               +-----------------------------------+
                                 |
                        puerto 3000 (HTTP)
                                 v
               +-----------------------------------+
               |        Servicio Web (Next.js)     |
               |        Contenedor: web-app        |
               +-----------------------------------+
                                 |
                        puerto 8000 (HTTP API)
                                 v
               +-----------------------------------+
               |        Servicio API (FastAPI)     |
               |        Contenedor: api-service    |
               +-----------------------------------+
                                 |
                        puerto 5432 (TCP SQL)
                                 v
               +-----------------------------------+
               |      Servicio BD (PostgreSQL)     |
               |        Contenedor: postgres-db    |
               +-----------------------------------+
```

---

## 🚀 Comandos Principales

Todos los comandos de esta sección se ejecutan desde la **raíz del repo**
(ahí vive `docker-compose.yml`), no desde `docker/`.

### 1. Iniciar todos los servicios
Para levantar la aplicación completa (Frontend, Backend y Base de Datos) en segundo plano:

```bash
make up
```

`make up` ejecuta `scripts/setup-env.sh` (crea el `.env` y genera los
secretos que sigan en `changeme-*`) y luego `docker compose up -d --build`.
Es idempotente: si ya tienes valores reales, los respeta.

Si prefieres invocar compose directamente, asegúrate antes de que el `.env`
tenga secretos válidos:

```bash
sh scripts/setup-env.sh   # o define tú mismo los secretos en .env
docker compose up -d --build
```

- **Frontend (Web):** [http://localhost:3000](http://localhost:3000)
- **Backend API Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **Base de Datos PostgreSQL:** `localhost:5432`

---

### 2. Ver Estado de los Contenedores
```bash
docker compose ps
```

---

### 3. Ver Logs en Tiempo Real
```bash
# Ver todos los logs
docker compose logs -f

# Ver logs de un servicio específico
docker compose logs -f api
docker compose logs -f web
```

---

### 4. Detener y Limpiar Servicios
```bash
# Detener contenedores
docker compose stop

# Detener y eliminar contenedores, redes y volúmenes
docker compose down -v
```

---

## 🔑 Variables de Entorno en Docker

Crea un archivo `.env` en la raíz del proyecto basándote en
[`.env.example`](../.env.example):

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres_password
POSTGRES_DB=smart_backlog_db
DATABASE_URL=postgresql+asyncpg://postgres:postgres_password@database:5432/smart_backlog_db

JWT_SECRET_KEY=changeme-generate-a-long-random-secret
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60

CORS_ORIGINS=http://localhost:3000

AGENT_CONFIG_ENCRYPTION_KEY=changeme-generate-a-fernet-key

WHISPER_MODEL_SIZE=base

NEXT_PUBLIC_API_URL=http://localhost:8000
```

`JWT_SECRET_KEY` y `AGENT_CONFIG_ENCRYPTION_KEY` no tienen un valor real
por defecto a propósito — el servicio `api` rehúsa arrancar sin ellos (ver
`docker-compose.yml`). La forma recomendada de generarlos es `make setup-env`;
manualmente serían `openssl rand -hex 32` y
`openssl rand -base64 32 | tr '+/' '-_'` respectivamente.

`AGENT_CONFIG_ENCRYPTION_KEY` debe ser una clave **Fernet** válida: 32 bytes
en base64 url-safe. Dejar el placeholder `changeme-...` pasa el chequeo de
compose (la variable existe) pero rompe el cifrado, así que `Settings` la
valida al arrancar y el contenedor falla de inmediato con un mensaje claro
en vez de devolver un error 500 en la primera petición que la use.

> ⚠️ Rotar `AGENT_CONFIG_ENCRYPTION_KEY` deja ilegibles las `api_key` ya
> cifradas en `agent_config`; en entornos con datos, consérvala.

### Transcripción de audio (faster-whisper)

La transcripción de fuentes de audio para armar el corpus de análisis corre
**localmente dentro del contenedor `api`** (faster-whisper, sobre CPU), sin
depender de una API externa ni de una key adicional. El modelo
(`WHISPER_MODEL_SIZE`, por defecto `base`) se descarga una sola vez desde
Hugging Face Hub la primera vez que se transcribe un audio — el contenedor
`api` necesita salida a internet en ese momento — y queda cacheado en el
volumen `whisper_model_cache` para no volver a descargarlo en reinicios
posteriores.

---

## 🚂 Despliegue en Railway

Cada servicio de Railway (API y web) se conecta al repo **sin Root Directory**
(vacío: el build usa la raíz del repo como contexto) y con
**Settings → Config-as-code → Railway Config File** apuntando a su archivo:

| Servicio | Config file | Variables |
| :--- | :--- | :--- |
| API | `/api/railway.json` | `DATABASE_URL=${{Postgres.DATABASE_URL}}`, `JWT_SECRET_KEY`, `AGENT_CONFIG_ENCRYPTION_KEY`, `CORS_ORIGINS` (URL pública de la web), `STORAGE_ROOT` (ruta de un volumen montado) |
| Web | `/web/railway.json` | `NEXT_PUBLIC_API_URL` (URL pública de la API; se incrusta en el build), `API_INTERNAL_URL` (`http://${{api.RAILWAY_PRIVATE_DOMAIN}}:${{api.PORT}}` o la URL pública de la API) |

Cada `railway.json` fija su `dockerfilePath` (`api/Dockerfile` o
`web/Dockerfile`) y `watchPatterns`, para que un cambio en `web/` no
redespliegue la API y viceversa. La base de datos es el plugin Postgres de
Railway: `api/start.sh` convierte su `DATABASE_URL` (`postgresql://`) al
driver `asyncpg` y aplica las migraciones de Alembic al arrancar, sin
necesidad de `schema.sql`.

Sin un volumen montado en `STORAGE_ROOT`, las fuentes subidas se pierden en
cada redeploy.
