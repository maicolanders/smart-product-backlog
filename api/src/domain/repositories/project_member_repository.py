from abc import ABC, abstractmethod

from src.domain.models.project_member import ProjectMember


class ProjectMemberRepositoryInterface(ABC):
    @abstractmethod
    async def add(self, member: ProjectMember) -> ProjectMember:
        pass

    @abstractmethod
    async def get_by_project_and_user(
        self, project_id: str, user_id: str
    ) -> ProjectMember | None:
        pass

    @abstractmethod
    async def list_by_project(self, project_id: str) -> list[ProjectMember]:
        pass
