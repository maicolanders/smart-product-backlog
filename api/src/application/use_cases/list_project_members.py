from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.project_member import ProjectMember
from src.domain.models.user import User
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_repository import UserRepositoryInterface


class ListProjectMembersUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        member_repository: ProjectMemberRepositoryInterface,
        user_repository: UserRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.member_repository = member_repository
        self.user_repository = user_repository

    async def execute(self, project_id: UUID) -> list[tuple[ProjectMember, User]]:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        members = await self.member_repository.list_by_project(str(project_id))
        result: list[tuple[ProjectMember, User]] = []
        for member in members:
            user = await self.user_repository.get_by_id(str(member.user_id))
            if user:
                result.append((member, user))
        return result
