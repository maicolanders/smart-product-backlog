from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.source import Source
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.source_repository import SourceRepositoryInterface


class ListProjectSourcesUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        source_repository: SourceRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.source_repository = source_repository

    async def execute(self, project_id: UUID) -> list[Source]:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        return await self.source_repository.list_by_project(str(project_id))
