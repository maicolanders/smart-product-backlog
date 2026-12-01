-- Smart Product Backlog — esquema relacional (PostgreSQL)
-- Generado a partir de database/schemas/erd.mmd — mantener ambos sincronizados.
-- Los ajustes al modelo se aplican aquí y se reflejan como migraciones de
-- Alembic (database/migrations/) cuando el backend implemente los modelos
-- ORM en api/src/infrastructure/database/models/.

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE team (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(200) NOT NULL,
    description     TEXT,
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE "user" (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    first_name      VARCHAR(100) NOT NULL,
    last_name       VARCHAR(100) NOT NULL,
    email           VARCHAR(255) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL, -- hash bcrypt, nunca texto plano
    role            VARCHAR(50)  NOT NULL DEFAULT 'member',
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE project (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(200) NOT NULL,
    description     TEXT,
    project_type    VARCHAR(50), -- 'web' | 'mobile' | 'interno' | 'otro'
    settings        JSONB NOT NULL DEFAULT '{}', -- configuración general del proyecto
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE team_project (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    team_id         UUID NOT NULL REFERENCES team(id) ON DELETE CASCADE,
    project_id      UUID NOT NULL REFERENCES project(id) ON DELETE CASCADE,
    UNIQUE (team_id, project_id)
);

-- role: rol scrum del miembro dentro del equipo ('developer' | 'scrum_master'
-- | 'product_owner' | 'stakeholder' | 'other'). Un usuario puede estar en
-- varios equipos (a diferencia del user.team_id de un ajuste anterior, que
-- este reemplaza: un solo equipo por usuario no alcanzaba para modelar
-- roles de scrum por equipo).
CREATE TABLE team_member (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    team_id         UUID NOT NULL REFERENCES team(id) ON DELETE CASCADE,
    user_id         UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    role            VARCHAR(30) NOT NULL DEFAULT 'developer',
    joined_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (team_id, user_id)
);

CREATE TABLE project_member (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES project(id) ON DELETE CASCADE,
    user_id         UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    role_in_project VARCHAR(50) NOT NULL DEFAULT 'member',
    joined_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (project_id, user_id)
);

-- Credenciales de proveedores de IA por usuario (cuenta), no por proyecto:
-- se configuran una vez en Configuración y quedan disponibles para analizar
-- cualquiera de los proyectos del usuario. api_key_encrypted se cifra en la
-- capa de aplicación (Fernet, clave en variable de entorno) antes de
-- insertarse; jamás se guarda en texto plano. base_url es para proveedores
-- locales/self-hosted (Ollama, HuggingFace TGI, etc.), que normalmente no
-- requieren api_key.
CREATE TABLE agent_config (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    provider            VARCHAR(50) NOT NULL, -- 'openai' | 'anthropic' | 'gemini' | 'deepseek' | 'ollama' | 'huggingface' | 'otro'
    model_name          VARCHAR(100),
    base_url            VARCHAR(500), -- proveedores locales/self-hosted (Ollama, HF, etc.)
    api_key_encrypted   TEXT, -- nulo para proveedores locales sin key
    is_active           BOOLEAN NOT NULL DEFAULT true,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- status: 'uploaded' (cargada, disponible para analizar) -> 'processed'
-- (ya incluida en un análisis con IA). Permite reutilizar una fuente
-- cargada en una sesión anterior que no se llegó a analizar.
CREATE TABLE source (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES project(id) ON DELETE CASCADE,
    uploaded_by     UUID REFERENCES project_member(id) ON DELETE SET NULL,
    type            VARCHAR(50) NOT NULL, -- 'audio' | 'documentos' | 'imagenes' | 'texto'
    file_name       VARCHAR(255),
    storage_path    VARCHAR(500),
    status          VARCHAR(20) NOT NULL DEFAULT 'uploaded',
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE transcription (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id       UUID NOT NULL REFERENCES source(id) ON DELETE CASCADE,
    content         TEXT NOT NULL
);

CREATE TABLE pipeline_run (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES project(id) ON DELETE CASCADE,
    status          VARCHAR(50) NOT NULL DEFAULT 'pending',
    current_stage   INT NOT NULL DEFAULT 1
);

CREATE TABLE pipeline_stage (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id          UUID NOT NULL REFERENCES pipeline_run(id) ON DELETE CASCADE,
    stage_number    INT NOT NULL,
    status          VARCHAR(50) NOT NULL DEFAULT 'pending',
    UNIQUE (run_id, stage_number)
);

CREATE TABLE hitl_validation (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    stage_id        UUID NOT NULL REFERENCES pipeline_stage(id) ON DELETE CASCADE,
    user_id         UUID NOT NULL REFERENCES "user"(id),
    decision        VARCHAR(50) NOT NULL,
    changes         TEXT,
    validated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE epic (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES project(id) ON DELETE CASCADE,
    title           VARCHAR(255) NOT NULL,
    description     TEXT
);

CREATE TABLE epic_history (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    epic_id         UUID NOT NULL REFERENCES epic(id) ON DELETE CASCADE,
    changed_by      UUID NOT NULL REFERENCES "user"(id),
    field_changed   VARCHAR(100) NOT NULL,
    old_value       TEXT,
    new_value       TEXT,
    changed_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- status recorre las etapas del pipeline: 'draft' (etapa 1, generada) ->
-- 'classified' (etapa 2) -> 'estimated' (etapa 3) -> 'prioritized' (etapa 4)
-- -> 'approved' (etapa 5). El CHECK exige responsable asignado desde que
-- la HU sale de 'draft', es decir, antes de que la etapa 2 la clasifique.
CREATE TABLE user_story (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    epic_id         UUID NOT NULL REFERENCES epic(id) ON DELETE CASCADE,
    assignee_id     UUID REFERENCES "user"(id) ON DELETE SET NULL, -- responsable de la HU (Tradicional)
    agent_config_id UUID REFERENCES agent_config(id) ON DELETE SET NULL, -- agente responsable (IA)
    role            VARCHAR(255),
    need            TEXT,
    benefit         TEXT,
    acceptance_criteria TEXT[] NOT NULL DEFAULT '{}', -- criterios de aceptación, en orden
    story_type      VARCHAR(20), -- 'IA' | 'Tradicional'
    status          VARCHAR(50) NOT NULL DEFAULT 'draft',
    CONSTRAINT chk_user_story_assignee_by_stage2
        CHECK (status = 'draft' OR assignee_id IS NOT NULL OR agent_config_id IS NOT NULL)
);

CREATE TABLE user_story_history (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID NOT NULL REFERENCES user_story(id) ON DELETE CASCADE,
    changed_by      UUID NOT NULL REFERENCES "user"(id),
    field_changed   VARCHAR(100) NOT NULL,
    old_value       TEXT,
    new_value       TEXT,
    changed_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE story_source (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID NOT NULL REFERENCES user_story(id) ON DELETE CASCADE,
    source_id       UUID NOT NULL REFERENCES source(id) ON DELETE CASCADE,
    excerpt         TEXT,
    UNIQUE (story_id, source_id)
);

CREATE TABLE classification (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID NOT NULL REFERENCES user_story(id) ON DELETE CASCADE,
    type            VARCHAR(20) NOT NULL, -- 'IA' | 'Tradicional'
    justification   TEXT
);

CREATE TABLE estimation (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID NOT NULL REFERENCES user_story(id) ON DELETE CASCADE,
    effort          DECIMAL(10, 2), -- puntaje preliminar calculado por el backend (no horas ni SP)
    uncertainty     DECIMAL(5, 2),  -- valor del factor incertidumbre (1-5)
    factors         JSONB NOT NULL DEFAULT '[]', -- [{key, value 1-5 | null, justification}]
    questions       JSONB NOT NULL DEFAULT '[]', -- preguntas previas del agente: [{question, answer}]
    confidence      VARCHAR(10),    -- 'baja' | 'media' | 'alta'
    story_points    INT,            -- banda Fibonacci; NULL si falta un factor o es spike
    needs_spike     BOOLEAN NOT NULL DEFAULT FALSE,
    adjusted_by_user BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT uq_estimation_story_id UNIQUE (story_id)
);

CREATE TABLE prioritization (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    story_id        UUID NOT NULL REFERENCES user_story(id) ON DELETE CASCADE,
    method          VARCHAR(50) NOT NULL, -- 'MoSCoW' | 'WSJF' | 'valor_esfuerzo'
    score           DECIMAL(10, 4), -- puntaje del método; NULL si falta algún dato
    priority        INT,            -- posición en el backlog (1 = más prioritaria)
    factors         JSONB NOT NULL DEFAULT '[]', -- valor, urgencia, reducción de riesgo: [{key, value 1-5 | null, justification}]
    moscow          VARCHAR(10),    -- 'Must' | 'Should' | 'Could' | 'Won''t'
    moscow_justification TEXT,
    questions       JSONB NOT NULL DEFAULT '[]', -- preguntas previas del agente: [{question, answer}]
    confidence      VARCHAR(10),    -- 'baja' | 'media' | 'alta'
    adjusted_by_user BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT uq_prioritization_story_id UNIQUE (story_id)
);

-- Especificación técnica por épica del backlog final (generada por la IA
-- una vez aprobada la etapa 5). content: {overview, components, data_model,
-- api_endpoints: [{method, path, description}], risks,
-- stories: [{story_id, technical_notes, tasks, tests}]}.
CREATE TABLE technical_spec (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES project(id) ON DELETE CASCADE,
    epic_id         UUID NOT NULL REFERENCES epic(id) ON DELETE CASCADE,
    content         JSONB NOT NULL,
    generated_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_technical_spec_epic_id UNIQUE (epic_id)
);

-- ---- Ejecución Scrum: sprints, tablero, ceremonias y defectos ----
CREATE TABLE sprint (
    id               UUID PRIMARY KEY,
    project_id       UUID NOT NULL REFERENCES project(id) ON DELETE CASCADE,
    number           INTEGER NOT NULL,
    goal             TEXT,
    start_date       DATE NOT NULL,
    end_date         DATE NOT NULL,
    status           VARCHAR(20) NOT NULL,          -- planned | active | closed
    committed_points INTEGER NOT NULL DEFAULT 0,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_sprint_project_number UNIQUE (project_id, number)
);

CREATE TABLE sprint_item (
    id            UUID PRIMARY KEY,
    sprint_id     UUID NOT NULL REFERENCES sprint(id) ON DELETE CASCADE,
    story_id      UUID NOT NULL REFERENCES user_story(id) ON DELETE CASCADE,
    story_points  INTEGER NOT NULL DEFAULT 0,
    board_status  VARCHAR(20) NOT NULL,             -- todo | in_progress | review | done
    review_result VARCHAR(20),                      -- accepted | rejected
    carried_over  BOOLEAN NOT NULL DEFAULT false,
    started_at    TIMESTAMPTZ,
    done_at       TIMESTAMPTZ,
    CONSTRAINT uq_sprint_item_story UNIQUE (sprint_id, story_id)
);

CREATE TABLE sprint_item_event (
    id             UUID PRIMARY KEY,
    sprint_item_id UUID NOT NULL REFERENCES sprint_item(id) ON DELETE CASCADE,
    from_status    VARCHAR(20) NOT NULL,
    to_status      VARCHAR(20) NOT NULL,
    changed_by     UUID REFERENCES "user"(id) ON DELETE SET NULL,
    changed_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE ceremony (
    id         UUID PRIMARY KEY,
    sprint_id  UUID NOT NULL REFERENCES sprint(id) ON DELETE CASCADE,
    type       VARCHAR(20) NOT NULL,                -- planning | daily | review | retro
    held_on    DATE NOT NULL,
    notes      TEXT,
    created_by UUID REFERENCES "user"(id) ON DELETE SET NULL,
    CONSTRAINT uq_ceremony_sprint_type_day UNIQUE (sprint_id, type, held_on)
);

CREATE TABLE daily_entry (
    id          UUID PRIMARY KEY,
    ceremony_id UUID NOT NULL REFERENCES ceremony(id) ON DELETE CASCADE,
    user_id     UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    yesterday   TEXT,
    today       TEXT,
    blockers    TEXT,
    mood        INTEGER NOT NULL CONSTRAINT chk_daily_entry_mood CHECK (mood BETWEEN 1 AND 5),
    CONSTRAINT uq_daily_entry_user UNIQUE (ceremony_id, user_id)
);

CREATE TABLE retro_item (
    id          UUID PRIMARY KEY,
    ceremony_id UUID NOT NULL REFERENCES ceremony(id) ON DELETE CASCADE,
    category    VARCHAR(20) NOT NULL,               -- went_well | to_improve | action
    text        TEXT NOT NULL,
    owner_id    UUID REFERENCES "user"(id) ON DELETE SET NULL,
    done        BOOLEAN NOT NULL DEFAULT false
);

CREATE TABLE health_score (
    id          UUID PRIMARY KEY,
    ceremony_id UUID NOT NULL REFERENCES ceremony(id) ON DELETE CASCADE,
    user_id     UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
    dimension   VARCHAR(40) NOT NULL,
    score       INTEGER NOT NULL CONSTRAINT chk_health_score_range CHECK (score BETWEEN 1 AND 5),
    CONSTRAINT uq_health_score UNIQUE (ceremony_id, user_id, dimension)
);

CREATE TABLE defect (
    id          UUID PRIMARY KEY,
    sprint_id   UUID NOT NULL REFERENCES sprint(id) ON DELETE CASCADE,
    story_id    UUID REFERENCES user_story(id) ON DELETE SET NULL,
    title       TEXT NOT NULL,
    severity    VARCHAR(10) NOT NULL,               -- baja | media | alta
    escaped     BOOLEAN NOT NULL DEFAULT false,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    resolved_at TIMESTAMPTZ
);

CREATE INDEX idx_project_member_user ON project_member(user_id);
CREATE INDEX idx_team_project_project ON team_project(project_id);
CREATE INDEX idx_team_member_user ON team_member(user_id);
CREATE INDEX idx_agent_config_user ON agent_config(user_id);
CREATE INDEX idx_source_project ON source(project_id);
CREATE INDEX idx_epic_project ON epic(project_id);
CREATE INDEX idx_epic_history_epic ON epic_history(epic_id);
CREATE INDEX idx_user_story_epic ON user_story(epic_id);
CREATE INDEX idx_user_story_assignee ON user_story(assignee_id);
CREATE INDEX idx_user_story_history_story ON user_story_history(story_id);
CREATE INDEX idx_hitl_validation_stage ON hitl_validation(stage_id);
CREATE INDEX idx_technical_spec_project ON technical_spec(project_id);
CREATE INDEX ix_sprint_project_id ON sprint(project_id);
CREATE INDEX ix_sprint_item_sprint_id ON sprint_item(sprint_id);
CREATE INDEX ix_sprint_item_event_sprint_item_id ON sprint_item_event(sprint_item_id);
CREATE INDEX ix_ceremony_sprint_id ON ceremony(sprint_id);
CREATE INDEX ix_daily_entry_ceremony_id ON daily_entry(ceremony_id);
CREATE INDEX ix_retro_item_ceremony_id ON retro_item(ceremony_id);
CREATE INDEX ix_health_score_ceremony_id ON health_score(ceremony_id);
CREATE INDEX ix_defect_sprint_id ON defect(sprint_id);

-- Registra la versión inicial de Alembic para sincronización con las migraciones
CREATE TABLE IF NOT EXISTS alembic_version (
    version_num VARCHAR(32) NOT NULL PRIMARY KEY
);
INSERT INTO alembic_version (version_num) VALUES ('d5e2b8f0a3c4') ON CONFLICT DO NOTHING;
