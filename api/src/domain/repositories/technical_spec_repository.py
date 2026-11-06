from abc import ABC, abstractmethod

from src.domain.models.technical_spec import TechnicalSpec


class TechnicalSpecRepositoryInterface(ABC):
    @abstractmethod
    async def upsert(self, spec: TechnicalSpec) -> TechnicalSpec:
        """Una épica tiene una única spec vigente: regenerarla la reemplaza."""
        pass

    @abstractmethod
    async def list_by_project(self, project_id: str) -> list[TechnicalSpec]:
        pass
