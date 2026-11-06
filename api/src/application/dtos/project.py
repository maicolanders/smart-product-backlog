from datetime import datetime

from pydantic import BaseModel, Field


class CreateProjectRequestDTO(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    description: str | None = None
    project_type: str | None = Field(default=None, max_length=50)
    team_id: str | None = None
    # Plantilla de proyecto: fija el tipo (si no se envía) y el método de priorización.
    template_key: str | None = Field(default=None, max_length=50)


class ProjectResponseDTO(BaseModel):
    id: str
    name: str
    description: str | None
    project_type: str | None
    created_at: datetime


class ProjectListItemResponseDTO(BaseModel):
    id: str
    name: str
    description: str | None
    project_type: str | None
    created_at: datetime
    member_count: int
    source_count: int
    my_role: str
    # Etapa en curso del pipeline (6 = backlog final aprobado) y su estado.
    current_stage: int
    stage_status: str


class ProjectListResponseDTO(BaseModel):
    items: list[ProjectListItemResponseDTO]
    total: int
    page: int
    page_size: int


class ProjectTemplateResponseDTO(BaseModel):
    key: str
    name: str
    summary: str
    project_type: str
    prioritization_method: str
    prioritization_method_label: str
    description: str
    suggested_sources: list[str]
