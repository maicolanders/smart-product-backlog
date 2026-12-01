from abc import ABC, abstractmethod

from src.domain.models.sprint import Sprint, SprintItem, SprintItemEvent


class SprintRepositoryInterface(ABC):
    @abstractmethod
    async def create(self, sprint: Sprint, items: list[SprintItem]) -> Sprint:
        pass

    @abstractmethod
    async def get_by_id(self, sprint_id: str) -> Sprint | None:
        pass

    @abstractmethod
    async def list_by_project(self, project_id: str) -> list[Sprint]:
        pass

    @abstractmethod
    async def update(self, sprint: Sprint) -> Sprint:
        pass

    @abstractmethod
    async def delete(self, sprint_id: str) -> None:
        pass

    @abstractmethod
    async def list_items(self, sprint_ids: list[str]) -> list[SprintItem]:
        pass

    @abstractmethod
    async def get_item(self, item_id: str) -> SprintItem | None:
        pass

    @abstractmethod
    async def update_item(self, item: SprintItem, event: SprintItemEvent | None) -> SprintItem:
        """Guarda el item y, si cambió de columna, el evento del movimiento."""

    @abstractmethod
    async def list_events(self, item_ids: list[str]) -> list[SprintItemEvent]:
        pass
