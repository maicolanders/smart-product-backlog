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
| `team` / `team_member` | Un equipo y sus miembros, cada uno con un rol de scrum (`developer`/`scrum_master`/`product_owner`/...). Un usuario puede pertenecer a varios equipos. |
| `team_project` | Un equipo puede estar asignado a uno o más proyectos (muchos-a-muchos). |
| `project` / `project_member` | Un proyecto (con `project_type` y `settings` general) y sus miembros directos (muchos-a-muchos entre `user` y `project`, con rol por proyecto). |
| `agent_config` | Configuración de conexión a proveedores de IA por proyecto: proveedor (OpenAI/Claude/Gemini/DeepSeek/Ollama/HuggingFace/otro), modelo, `base_url` (proveedores locales) y API key cifrada. |
| `source` / `transcription` | Fuentes cargadas (audio/documento), su ruta de almacenamiento y la transcripción generada. |
| `pipeline_run` / `pipeline_stage` | Ejecución del pipeline de 5 etapas y su avance por proyecto. |
| `hitl_validation` | Registro de validación humana obligatoria por etapa: quién, cuándo, qué cambió. |
| `epic` / `epic_history` | Épicas y su historial de cambios (campo, valor anterior/nuevo, quién y cuándo). |
| `user_story` / `user_story_history` | Historias de usuario, con sus criterios de aceptación (`acceptance_criteria`, arreglo de texto), responsable (`assignee_id`) y su propio historial de cambios. |
| `story_source` | Trazabilidad: referencia de cada HU al fragmento de la fuente del que salió. |
| `classification` | Etiqueta HU-IA / HU-Tradicional de cada historia, con justificación. |
| `estimation` | Estimación de esfuerzo por HU (método diferenciado si es HU-IA). |
| `prioritization` | Prioridad calculada por HU según el método configurado (MoSCoW/WSJF/valor-esfuerzo). |

### Ajustes aplicados

**1. Registro de usuario.** `user` gana `password_hash` (bcrypt) y se separa
`name` en `first_name`/`last_name`; `email` queda `UNIQUE` como login.

**2. Responsable por HU, equipos, configuración de proyecto y agentes de IA.**
- `user_story.assignee_id` → `user.id`: responsable de la historia (nullable, referencia directamente a `user` igual que `hitl_validation.user_id`, no a `project_member`, para mantener el mismo patrón en todo el esquema).
- `team` + `user.team_id` (un usuario pertenece a lo sumo un equipo) + `team_project` (un equipo puede estar en 1+ proyectos).
- `project.project_type` y `project.settings` (JSONB, config general flexible) — `project_type` coincide con el selector "Tipo de proyecto" ya construido en `web/`.
- `source.storage_path` ya cubría la ruta de archivos cargados por proyecto — no fue necesario ningún cambio ahí.
- `agent_config`: `provider` (openai/anthropic/gemini/...), `model_name`, `api_key_encrypted`. **La API key se cifra en la capa de aplicación antes de insertarse** (p. ej. Fernet/AES con la clave de cifrado en una variable de entorno, nunca en la base ni en el código) — la columna nunca contiene texto plano.
- `epic_history` y `user_story_history`: una tabla de historial por entidad (en vez de una tabla polimórfica única) para mantener claves foráneas reales y simples.

**3. Responsable obligatorio desde la etapa 2.** `user_story` gana el
`CHECK chk_user_story_assignee_by_stage2`: mientras `status = 'draft'`
(etapa 1, recién generada) `assignee_id` puede ser nulo, pero para
cualquier otro estado (`classified`, `estimated`, `prioritized`,
`approved` — etapas 2 en adelante) la base de datos exige que ya tenga
responsable: un usuario (`assignee_id`, HU Tradicional) o un agente de IA
(`agent_config_id`, HU IA). Enforcement a nivel de base de datos, no solo
de aplicación.

**4. Estado de las fuentes (carga de archivos / grabación de audio).**
`source` gana `status` (`'uploaded'` por defecto -> `'processed'`) y
`created_at`. Una fuente cargada en una sesión que no alcanzó a analizarse
queda disponible (`uploaded`) para retomarla después desde el historial del
proyecto; una vez incluida en un análisis pasa a `processed` y deja de
ofrecerse para volver a seleccionarla.

**5. Equipos con roles de scrum, asignación de equipo a proyecto y
proveedores de IA locales.**
- `team_member` (nueva): reemplaza a `user.team_id` del ajuste 2, que
  quedaba corto — solo permitía **un** equipo por usuario y no tenía dónde
  guardar un rol. Resuelve la nota de diseño abierta desde entonces: la
  membresía de proyecto real puede derivarse de aquí (un dev en varios
  equipos, cada membresía con su propio rol scrum: `developer`,
  `scrum_master`, `product_owner`, `stakeholder`, `other`). `user.team_id`
  y su índice se eliminan.
- Al crear un proyecto seleccionando un equipo, el backend crea
  `team_project` y además da de alta como `project_member` a cada
  `team_member` de ese equipo, copiando su rol como `role_in_project`
  inicial (queda editable por proyecto después, tal como se pidió: "en
  cada proyecto el usuario puede tener roles distintos"). `project_member`
  directo sigue existiendo para agregar gente fuera del equipo asignado.
- Búsqueda/alta de miembros de equipo por correo: usa `user.email` (ya
  `UNIQUE`), sin tabla nueva.
- `agent_config` gana `base_url` (nullable) para proveedores locales o
  self-hosted (Ollama, HuggingFace, etc.) que se conectan por URL en vez
  de API key; `api_key_encrypted` pasa a nullable porque esos proveedores
  normalmente no la requieren. `provider` admite ahora también
  `deepseek`, `ollama`, `huggingface`.

**6. `agent_config` deja de estar amarrada a un proyecto.**
`agent_config.project_id` se reemplaza por `agent_config.user_id`: la
configuración del agente de IA se hace una vez por cuenta (en
Configuración → Agentes de IA) y queda disponible para todos los
proyectos del usuario, en vez de tener que repetirla proyecto por
proyecto. Al crear o analizar un proyecto sin ningún agente configurado,
la aplicación lo indica con un mensaje informativo (no bloqueante) en
vez de exigir la configuración antes de continuar.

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
