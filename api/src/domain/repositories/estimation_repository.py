from abc import ABC, abstractmethod

from src.domain.models.estimation import Estimation


class EstimationRepositoryInterface(ABC):
    @abstractmethod
    async def upsert(self, estimation: Estimation) -> Estimation:
        """Reemplaza la estimación vigente de esa historia (solo se conserva
        la actual, que el humano puede ajustar o volver a pedir al agente)."""
        pass

    @abstractmethod
    async def get_by_story_id(self, story_id: str) -> Estimation | None:
        pass

    @abstractmethod
    async def get_by_story_ids(self, story_ids: list[str]) -> dict[str, Estimation]:
        pass
