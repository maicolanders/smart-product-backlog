from abc import ABC, abstractmethod

from src.domain.models.project import Project, ProjectListEntry, ProjectStoryTotals


class ProjectRepositoryInterface(ABC):
    @abstractmethod
    async def create(self, project: Project) -> Project:
        pass

    @abstractmethod
    async def get_by_id(self, project_id: str) -> Project | None:
        pass

    @abstractmethod
    async def update_settings(self, project_id: str, settings: dict) -> Project:
        pass

    @abstractmethod
    async def list_by_user(
        self,
        user_id: str,
        search: str | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[list[ProjectListEntry], int]:
        """Devuelve (filas, total), con el avance del pipeline de cada proyecto."""
        pass

    @abstractmethod
    async def story_totals(self, project_ids: list[str]) -> dict[str, ProjectStoryTotals]:
        """HU, Story Points estimados e HU de tipo IA por proyecto."""
        pass
