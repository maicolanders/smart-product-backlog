from datetime import datetime

from pydantic import BaseModel, Field


class CreateProjectRequestDTO(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    description: str | None = None
    project_type: str | None = Field(default=None, max_length=50)
    team_id: str | None = None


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


class ProjectListResponseDTO(BaseModel):
    items: list[ProjectListItemResponseDTO]
    total: int
    page: int
    page_size: int
