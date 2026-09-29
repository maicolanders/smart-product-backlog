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

El modelo completo (ERD) vive en [`schemas/erd.mmd`](./schemas/erd.mmd) (Mermaid,
editable) y su DDL equivalente en [`schemas/schema.sql`](./schemas/schema.sql)
(PostgreSQL). **Estos dos archivos son la fuente de verdad** — cualquier
ajuste al modelo se hace ahí primero, no directamente en migraciones sueltas.

Entidades principales:

| Entidad | Propósito |
| :--- | :--- |
| `user` | Cuenta de usuario: nombre, apellido, correo (login), contraseña (hash bcrypt) y rol. |
| `project` / `project_member` | Un proyecto y sus miembros (relación muchos-a-muchos entre `user` y `project`, con rol por proyecto). |
| `source` / `transcription` | Fuentes cargadas (audio/documento) y su transcripción generada. |
| `pipeline_run` / `pipeline_stage` | Ejecución del pipeline de 5 etapas y su avance por proyecto. |
| `hitl_validation` | Registro de validación humana obligatoria por etapa: quién, cuándo, qué cambió. |
| `epic` / `user_story` | Épicas y las historias de usuario que contienen. |
| `story_source` | Trazabilidad: referencia de cada HU al fragmento de la fuente del que salió. |
| `classification` | Etiqueta HU-IA / HU-Tradicional de cada historia, con justificación. |
| `estimation` | Estimación de esfuerzo por HU (método diferenciado si es HU-IA). |
| `prioritization` | Prioridad calculada por HU según el método configurado (MoSCoW/WSJF/valor-esfuerzo). |

### Supuestos del ERD

El diagrama original se recibió como imagen; dos tablas de unión tenían sus
columnas recortadas fuera de la captura, así que se completaron con el
mínimo necesario para que las relaciones dibujadas fueran válidas:

- **`project_member`**: se asumieron `project_id`, `user_id`, `role_in_project`, `joined_at`.
- **`story_source`**: se asumió `story_id`, `source_id` y `excerpt` (el fragmento citado, ya que el enunciado del proyecto pide conservar la referencia a la fuente).
- **`source.uploaded_by`**: no era visible en los atributos de `source` del diagrama original, pero es necesaria para que la relación `belongs_to` hacia `project_member` sea representable; se agregó como FK opcional.

Si alguno de estos tres no coincide con el diseño original, avisa para corregirlo.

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
