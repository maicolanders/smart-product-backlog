"""DTOs de lo que se construye sobre el backlog final: spec técnica,
reporte del proyecto y dashboard global."""

from datetime import datetime

from pydantic import BaseModel

from src.application.dtos.history import ValidationHistoryItemDTO
from src.application.dtos.smart_backlog import SmartBacklogResponseDTO, SmartBacklogStoryDTO

# ---- Spec técnica ----


class ApiEndpointSpecDTO(BaseModel):
    method: str
    path: str
    description: str


class StorySpecDTO(BaseModel):
    story: SmartBacklogStoryDTO
    technical_notes: str | None
    tasks: list[str]
    tests: list[str]


class EpicSpecDTO(BaseModel):
    epic_id: str
    epic_title: str
    epic_description: str | None
    story_points: int
    # False mientras la IA no haya generado la spec de esta épica.
    generated: bool
    generated_at: datetime | None
    overview: str | None
    components: list[str]
    data_model: list[str]
    api_endpoints: list[ApiEndpointSpecDTO]
    risks: list[str]
    stories: list[StorySpecDTO]


class TechnicalSpecResponseDTO(BaseModel):
    project_id: str
    project_name: str
    project_description: str | None
    epics: list[EpicSpecDTO]


# ---- Reporte del proyecto ----


class StoryRefDTO(BaseModel):
    id: str
    priority: int | None
    epic_title: str
    role: str | None
    need: str | None
    benefit: str | None
    story_type: str | None
    story_points: int | None
    moscow: str | None


class SprintDTO(BaseModel):
    number: int
    story_points: int
    stories: list[StoryRefDTO]


class WorkRisksDTO(BaseModel):
    spikes: list[StoryRefDTO]
    low_confidence: list[StoryRefDTO]
    oversized: list[StoryRefDTO]
    without_criteria: list[StoryRefDTO]


class WorkAnalysisDTO(BaseModel):
    velocity: int
    sprint_weeks: int
    total_sprints: int
    total_weeks: int
    must_sprints: int
    adjusted_percent: int
    confidence_counts: dict[str, int]
    sprints: list[SprintDTO]
    risks: WorkRisksDTO


class StageRejectionsDTO(BaseModel):
    stage_number: int
    rejections: int


class ValidationKpisDTO(BaseModel):
    total: int
    approved: int
    rejected: int
    rejections_by_stage: list[StageRejectionsDTO]


class ProjectReportResponseDTO(BaseModel):
    backlog: SmartBacklogResponseDTO
    work: WorkAnalysisDTO
    validations: ValidationKpisDTO


# ---- Dashboard global ----


class DashboardProjectDTO(BaseModel):
    id: str
    name: str
    current_stage: int
    stage_status: str
    stories: int
    story_points: int


class StageCountDTO(BaseModel):
    stage_number: int
    count: int


class DashboardResponseDTO(BaseModel):
    total_projects: int
    completed_projects: int
    total_stories: int
    total_story_points: int
    ia_stories: int
    approved_validations: int
    rejected_validations: int
    projects_by_stage: list[StageCountDTO]
    projects: list[DashboardProjectDTO]
    recent_validations: list[ValidationHistoryItemDTO]
