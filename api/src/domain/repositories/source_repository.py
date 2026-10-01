from abc import ABC, abstractmethod

from src.domain.models.source import Source


class SourceRepositoryInterface(ABC):
    @abstractmethod
    async def create(self, source: Source) -> Source:
        pass

    @abstractmethod
    async def list_by_project(self, project_id: str) -> list[Source]:
        pass

    @abstractmethod
    async def update_status(self, source_id: str, status: str) -> Source:
        pass
