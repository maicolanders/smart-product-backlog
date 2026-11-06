from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import UUID


@dataclass
class Project:
    id: UUID
    name: str
    description: str | None
    project_type: str | None
    created_at: datetime
    settings: dict[str, Any] = field(default_factory=dict)


@dataclass
class ProjectListEntry:
    """Fila del listado de proyectos de un usuario."""

    project: Project
    member_count: int
    source_count: int
    my_role: str
    # Etapa en curso del pipeline (6 = backlog final aprobado) y su estado.
    current_stage: int = 1
    stage_status: str = "pending"


@dataclass
class ProjectStoryTotals:
    stories: int = 0
    story_points: int = 0
    ia_stories: int = 0
