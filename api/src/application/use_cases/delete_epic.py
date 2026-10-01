from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.repositories.epic_repository import EpicRepositoryInterface


class DeleteEpicUseCase:
    def __init__(self, epic_repository: EpicRepositoryInterface):
        self.epic_repository = epic_repository

    async def execute(self, epic_id: UUID) -> None:
        epic = await self.epic_repository.get_by_id(str(epic_id))
        if not epic:
            raise EntityNotFoundException(f"Épica {epic_id} no encontrada")
        await self.epic_repository.delete(str(epic_id))
