from abc import ABC, abstractmethod

from src.domain.models.defect import Defect


class DefectRepositoryInterface(ABC):
    @abstractmethod
    async def create(self, defect: Defect) -> Defect:
        pass

    @abstractmethod
    async def get_by_id(self, defect_id: str) -> Defect | None:
        pass

    @abstractmethod
    async def update(self, defect: Defect) -> Defect:
        pass

    @abstractmethod
    async def list_by_sprints(self, sprint_ids: list[str]) -> list[Defect]:
        pass
