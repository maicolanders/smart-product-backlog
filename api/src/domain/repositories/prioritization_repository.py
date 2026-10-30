from abc import ABC, abstractmethod

from src.domain.models.prioritization import Prioritization


class PrioritizationRepositoryInterface(ABC):
    @abstractmethod
    async def upsert_many(self, prioritizations: list[Prioritization]) -> None:
        """Reemplaza la priorización vigente de cada historia en una sola
        transacción (al recalcular el orden cambian todas a la vez)."""
        pass

    @abstractmethod
    async def get_by_story_ids(self, story_ids: list[str]) -> dict[str, Prioritization]:
        pass
