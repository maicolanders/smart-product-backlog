# 🗄️ Database Service (`database`)

El módulo `database` gestiona la arquitectura de persistencia de datos relacional para **Smart Product Backlog**, incluyendo esquemas SQL, scripts de inicialización y migraciones.

---

## 🛠️ Tecnologías y Herramientas

- **Motor de Base de Datos:** PostgreSQL / SQLite (compatible con SQL relacional)
- **ORM / Mapeador Relacional:** [SQLAlchemy 2.0](https://www.sqlalchemy.org/)
- **Herramienta de Migraciones:** [Alembic](https://alembic.sqlalchemy.org/)
- **Lenguaje de Control:** SQL / Python

---

## 📁 Estructura del Módulo

```text
database/
├── migrations/         # Control de versiones de esquemas SQL (Alembic versions)
│   ├── env.py          # Configuración del entorno de migración
│   └── versions/       # Archivos de cambios en esquemas (001_initial.py, etc.)
├── schemas/            # Diagramas relacionales y scripts DDL en SQL puro
├── seeds/              # Datos iniciales / Fixtures para desarrollo y pruebas
├── alembic.ini         # Archivo de configuración global de Alembic
└── README.md           # Documentación técnica de la base de datos
```

---

## 📊 Modelo Relacional de Datos

El diseño de la base de datos almacena entidades clave del backlog:

1. **`products` (Productos):** Almacena la información de los proyectos/productos principales.
2. **`backlog_items` (Historias de Usuario / Tareas):** Registra los elementos del backlog, con atributos como título, descripción, estimación (puntos de historia), prioridad, estado (To Do, In Progress, Done) y fecha de creación.
3. **`users` (Usuarios):** Información de miembros del equipo, roles (Product Owner, Scrum Master, Developer).
4. **`tags` / `categories` (Etiquetas):** Clasificación temática para filtrado ágil de elementos.

---

## ⚙️ Configuración y Variables de Entorno

La conexión a la base de datos se configura en el archivo `.env` en la raíz del servicio de API (`api/.env`):

```env
# Ejemplo para PostgreSQL local
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/smart_backlog_db

# Ejemplo para SQLite local (Desarrollo ligero)
# DATABASE_URL=sqlite+aiosqlite:///./smart_backlog.db
```

---

## 🚀 Flujo de Trabajo con Migraciones (Alembic)

Para aplicar cambios en la estructura de la base de datos sin perder información:

### 1. Crear una nueva migración
Cuando modifiques un modelo ORM en el backend (`api/src/infrastructure/database/models/`):
```bash
cd api
uv run alembic revision --autogenerate -m "descripción_del_cambio"
```

### 2. Aplicar las migraciones a la Base de Datos
```bash
cd api
uv run alembic upgrade head
```

### 3. Revertir la última migración (Rollback)
```bash
cd api
uv run alembic downgrade -1
```

---

## ⚡ Ejecución Local con Docker

Puedes levantar un contenedor de PostgreSQL listo para usar ejecutando Docker Compose desde la raíz:

```bash
docker compose up -d database
```
La base de datos estará disponible en el puerto local `5432`.
