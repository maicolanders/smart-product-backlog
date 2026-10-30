from abc import ABC, abstractmethod

from src.domain.models.project import Project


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
    ) -> tuple[list[tuple[Project, int, int, str]], int]:
        """Devuelve (filas, total). Cada fila es
        (project, member_count, source_count, rol del usuario en el proyecto)."""
        pass
