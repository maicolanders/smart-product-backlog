from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.epic import Epic
from src.domain.repositories.epic_repository import EpicRepositoryInterface


class UpdateEpicUseCase:
    def __init__(self, epic_repository: EpicRepositoryInterface):
        self.epic_repository = epic_repository

    async def execute(self, epic_id: UUID, title: str, description: str | None) -> Epic:
        epic = await self.epic_repository.get_by_id(str(epic_id))
        if not epic:
            raise EntityNotFoundException(f"Épica {epic_id} no encontrada")
        epic.title = title
        epic.description = description
        return await self.epic_repository.update(epic)
