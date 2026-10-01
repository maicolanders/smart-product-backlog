from abc import ABC, abstractmethod

from src.domain.models.epic import Epic


class EpicRepositoryInterface(ABC):
    @abstractmethod
    async def create(self, epic: Epic) -> Epic:
        pass

    @abstractmethod
    async def get_by_id(self, epic_id: str) -> Epic | None:
        pass

    @abstractmethod
    async def list_by_project(self, project_id: str) -> list[Epic]:
        pass

    @abstractmethod
    async def update(self, epic: Epic) -> Epic:
        pass

    @abstractmethod
    async def delete(self, epic_id: str) -> None:
        pass
