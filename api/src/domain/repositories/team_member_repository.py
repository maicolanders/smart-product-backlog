from abc import ABC, abstractmethod

from src.domain.models.team_member import TeamMember


class TeamMemberRepositoryInterface(ABC):
    @abstractmethod
    async def add(self, member: TeamMember) -> TeamMember:
        pass

    @abstractmethod
    async def list_by_team(self, team_id: str) -> list[TeamMember]:
        pass

    @abstractmethod
    async def get_by_team_and_user(
        self, team_id: str, user_id: str
    ) -> TeamMember | None:
        pass
