from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID


@dataclass
class ApiEndpointSpec:
    method: str
    path: str
    description: str


@dataclass
class StorySpec:
    story_id: UUID
    technical_notes: str | None = None
    # Tareas de desarrollo, en el orden sugerido para implementarlas.
    tasks: list[str] = field(default_factory=list)
    # Casos de prueba derivados de los criterios de aceptación.
    tests: list[str] = field(default_factory=list)


@dataclass
class TechnicalSpec:
    """Especificación técnica de una épica del backlog final, generada por
    el agente de IA como punto de partida para el desarrollo."""

    id: UUID
    project_id: UUID
    epic_id: UUID
    overview: str
    components: list[str] = field(default_factory=list)
    data_model: list[str] = field(default_factory=list)
    api_endpoints: list[ApiEndpointSpec] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)
    stories: list[StorySpec] = field(default_factory=list)
    generated_at: datetime | None = None
