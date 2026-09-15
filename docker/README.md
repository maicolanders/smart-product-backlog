# 🐳 Docker Service & Containerization (`docker`)

El módulo `docker` contiene la infraestructura de contenedores para compilar, empaquetar y ejecutar **Smart Product Backlog** en cualquier entorno (Desarrollo, Staging o Producción) de manera consistente e independiente del sistema operativo.

---

## 🛠️ Herramientas Utilizadas

- **Motor de Contenedores:** [Docker Engine / Docker Desktop](https://www.docker.com/)
- **Orquestación:** [Docker Compose](https://docs.docker.com/compose/)
- **Imágenes Base:** Node.js 20 Alpine (Frontend) & Python 3.12 Slim (Backend) & PostgreSQL 16 Alpine (Database)

---

## 📁 Estructura del Módulo Docker

```text
docker/
├── Dockerfile.web      # Dockerfile multi-stage para el Frontend (Next.js)
├── Dockerfile.api      # Dockerfile optimizado para el Backend (FastAPI + uv)
├── docker-compose.yml  # Orquestación de servicios en entorno local/desarrollo
├── docker-compose.prod.yml # Orquestación optimizada para entorno de producción
├── .env.example        # Plantilla de variables de entorno para Docker
└── README.md           # Documentación técnica de Docker (este archivo)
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

### 1. Iniciar todos los servicios
Para levantar la aplicación completa (Frontend, Backend y Base de Datos) en segundo plano:

```bash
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

Crea un archivo `.env` en la raíz del proyecto basándote en `.env.example`:

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres_password
POSTGRES_DB=smart_backlog_db
DATABASE_URL=postgresql+asyncpg://postgres:postgres_password@database:5432/smart_backlog_db

NEXT_PUBLIC_API_URL=http://localhost:8000
```
