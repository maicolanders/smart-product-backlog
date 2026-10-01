from abc import ABC, abstractmethod

from src.domain.models.classification import Classification


class ClassificationRepositoryInterface(ABC):
    @abstractmethod
    async def upsert(self, classification: Classification) -> Classification:
        """Reemplaza la clasificación vigente de esa historia (la tabla no
        tiene timestamp para ordenar un historial; solo se conserva la
        clasificación actual, que el humano puede sobrescribir)."""
        pass

    @abstractmethod
    async def get_by_story_ids(self, story_ids: list[str]) -> dict[str, Classification]:
        pass
