from uuid import UUID

from src.domain.models.project import Project
from src.domain.repositories.project_repository import ProjectRepositoryInterface


class ListMyProjectsUseCase:
    def __init__(self, project_repository: ProjectRepositoryInterface):
        self.project_repository = project_repository

    async def execute(
        self,
        user_id: UUID,
        search: str | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[list[tuple[Project, int, int, str]], int]:
        return await self.project_repository.list_by_user(
            str(user_id), search=search, page=page, page_size=page_size
        )
