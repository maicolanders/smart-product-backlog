from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field

TeamRole = Literal["developer", "scrum_master", "product_owner", "stakeholder", "other"]


class CreateTeamRequestDTO(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    creator_role: TeamRole = "developer"


class AddTeamMemberRequestDTO(BaseModel):
    email: EmailStr
    role: TeamRole = "developer"


class TeamMemberResponseDTO(BaseModel):
    id: str
    user_id: str
    first_name: str
    last_name: str
    email: str
    role: TeamRole
    joined_at: datetime


class TeamResponseDTO(BaseModel):
    id: str
    name: str
    description: str | None
    created_at: datetime


class TeamDetailResponseDTO(TeamResponseDTO):
    members: list[TeamMemberResponseDTO]
