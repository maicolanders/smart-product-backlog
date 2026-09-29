from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.team import Team
from src.domain.models.team_member import TeamMember
from src.domain.models.user import User
from src.domain.repositories.team_member_repository import (
    TeamMemberRepositoryInterface,
)
from src.domain.repositories.team_repository import TeamRepositoryInterface
from src.domain.repositories.user_repository import UserRepositoryInterface


class GetTeamDetailUseCase:
    def __init__(
        self,
        team_repository: TeamRepositoryInterface,
        member_repository: TeamMemberRepositoryInterface,
        user_repository: UserRepositoryInterface,
    ):
        self.team_repository = team_repository
        self.member_repository = member_repository
        self.user_repository = user_repository

    async def execute(
        self, team_id: UUID
    ) -> tuple[Team, list[tuple[TeamMember, User]]]:
        team = await self.team_repository.get_by_id(str(team_id))
        if not team:
            raise EntityNotFoundException(f"Equipo {team_id} no encontrado")

        members = await self.member_repository.list_by_team(str(team_id))
        members_with_users: list[tuple[TeamMember, User]] = []
        for member in members:
            user = await self.user_repository.get_by_id(str(member.user_id))
            if user:
                members_with_users.append((member, user))

        return team, members_with_users
