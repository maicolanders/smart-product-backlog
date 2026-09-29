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
    async def list_by_user(self, user_id: str) -> list[Project]:
        pass
