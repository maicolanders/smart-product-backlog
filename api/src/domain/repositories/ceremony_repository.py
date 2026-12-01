from abc import ABC, abstractmethod
from datetime import date

from src.domain.models.ceremony import Ceremony, DailyEntry, HealthScore, RetroItem


class CeremonyRepositoryInterface(ABC):
    @abstractmethod
    async def find(self, sprint_id: str, type: str, held_on: date | None = None) -> Ceremony | None:
        """Ceremonia del sprint por tipo; `held_on` solo distingue las Daily."""

    @abstractmethod
    async def save(self, ceremony: Ceremony) -> Ceremony:
        pass

    @abstractmethod
    async def list_by_sprints(self, sprint_ids: list[str]) -> list[Ceremony]:
        pass

    @abstractmethod
    async def save_daily_entry(self, entry: DailyEntry) -> DailyEntry:
        """Crea o reemplaza la entrada del integrante en esa Daily."""

    @abstractmethod
    async def list_daily_entries(self, ceremony_ids: list[str]) -> list[DailyEntry]:
        pass

    @abstractmethod
    async def add_retro_item(self, item: RetroItem) -> RetroItem:
        pass

    @abstractmethod
    async def get_retro_item(self, item_id: str) -> RetroItem | None:
        pass

    @abstractmethod
    async def update_retro_item(self, item: RetroItem) -> RetroItem:
        pass

    @abstractmethod
    async def delete_retro_item(self, item_id: str) -> None:
        pass

    @abstractmethod
    async def list_retro_items(self, ceremony_id: str) -> list[RetroItem]:
        pass

    @abstractmethod
    async def replace_health_scores(
        self, ceremony_id: str, user_id: str, scores: list[HealthScore]
    ) -> None:
        pass

    @abstractmethod
    async def list_health_scores(self, ceremony_ids: list[str]) -> list[HealthScore]:
        pass
