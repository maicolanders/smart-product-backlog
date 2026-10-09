from typing import Annotated, Literal

from pydantic import BaseModel, Field


class AnalyzeProjectRequestDTO(BaseModel):
    source_ids: list[str] = Field(min_length=1)


class UserStoryResponseDTO(BaseModel):
    id: str
    epic_id: str
    role: str | None
    need: str | None
    benefit: str | None
    acceptance_criteria: list[str]
    story_type: str | None
    status: str
    assignee_id: str | None


class EpicResponseDTO(BaseModel):
    id: str
    project_id: str
    title: str
    description: str | None
    stories: list[UserStoryResponseDTO]


class BacklogResponseDTO(BaseModel):
    epics: list[EpicResponseDTO]


class UpdateEpicRequestDTO(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = None


class UpdateUserStoryRequestDTO(BaseModel):
    role: str | None = Field(default=None, max_length=255)
    need: str | None = None
    benefit: str | None = None
    acceptance_criteria: list[Annotated[str, Field(max_length=1000)]] | None = Field(
        default=None, max_length=30
    )


class PipelineStageResponseDTO(BaseModel):
    stage_number: int
    status: str


class PipelineStatusResponseDTO(BaseModel):
    run_status: str
    current_stage: int
    stages: list[PipelineStageResponseDTO]


class ValidateStageRequestDTO(BaseModel):
    decision: Literal["approved", "rejected"]
    changes: str | None = None
