from uuid import UUID

from src.domain.models.project import Project
from src.domain.repositories.project_repository import ProjectRepositoryInterface


class ListMyProjectsUseCase:
    def __init__(self, project_repository: ProjectRepositoryInterface):
        self.project_repository = project_repository

    async def execute(self, user_id: UUID) -> list[Project]:
        return await self.project_repository.list_by_user(str(user_id))
