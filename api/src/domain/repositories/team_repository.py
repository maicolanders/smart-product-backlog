from abc import ABC, abstractmethod

from src.domain.models.team import Team


class TeamRepositoryInterface(ABC):
    @abstractmethod
    async def create(self, team: Team) -> Team:
        pass

    @abstractmethod
    async def get_by_id(self, team_id: str) -> Team | None:
        pass

    @abstractmethod
    async def list_by_user(self, user_id: str) -> list[Team]:
        pass
