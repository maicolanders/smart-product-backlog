from typing import Literal

from pydantic import BaseModel


class ClassificationStoryResponseDTO(BaseModel):
    id: str
    epic_id: str
    epic_title: str
    role: str | None
    need: str | None
    benefit: str | None
    acceptance_criteria: list[str]
    story_type: str | None
    justification: str | None
    assignee_id: str | None
    agent_config_id: str | None
    status: str


class ClassificationReviewResponseDTO(BaseModel):
    stories: list[ClassificationStoryResponseDTO]


class UpdateStoryClassificationRequestDTO(BaseModel):
    story_type: Literal["IA", "Tradicional"]
    justification: str | None = None
    assignee_id: str | None = None
    agent_config_id: str | None = None


class ProjectMemberResponseDTO(BaseModel):
    user_id: str
    first_name: str
    last_name: str
    email: str
    role_in_project: str
