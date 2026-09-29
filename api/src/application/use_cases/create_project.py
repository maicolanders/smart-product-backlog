from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.models.project import Project
from src.domain.models.project_member import ProjectMember
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface

OWNER_ROLE = "owner"


class CreateProjectUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        member_repository: ProjectMemberRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.member_repository = member_repository

    async def execute(
        self,
        created_by_user_id: UUID,
        name: str | None,
        description: str | None,
        project_type: str | None,
    ) -> Project:
        project = Project(
            id=uuid4(),
            name=name.strip() if name and name.strip() else "Proyecto sin título",
            description=description,
            project_type=project_type,
            created_at=datetime.now(timezone.utc),
        )
        created = await self.project_repository.create(project)

        member = ProjectMember(
            id=uuid4(),
            project_id=created.id,
            user_id=created_by_user_id,
            role_in_project=OWNER_ROLE,
            joined_at=datetime.now(timezone.utc),
        )
        await self.member_repository.add(member)

        return created
