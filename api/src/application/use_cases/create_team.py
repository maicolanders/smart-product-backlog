from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.models.team import Team
from src.domain.models.team_member import TeamMember
from src.domain.repositories.team_member_repository import (
    TeamMemberRepositoryInterface,
)
from src.domain.repositories.team_repository import TeamRepositoryInterface


class CreateTeamUseCase:
    def __init__(
        self,
        team_repository: TeamRepositoryInterface,
        member_repository: TeamMemberRepositoryInterface,
    ):
        self.team_repository = team_repository
        self.member_repository = member_repository

    async def execute(
        self,
        created_by_user_id: UUID,
        name: str,
        description: str | None,
        creator_role: str,
    ) -> Team:
        team = Team(
            id=uuid4(),
            name=name.strip(),
            description=description,
            created_at=datetime.now(timezone.utc),
        )
        created = await self.team_repository.create(team)

        member = TeamMember(
            id=uuid4(),
            team_id=created.id,
            user_id=created_by_user_id,
            role=creator_role,
            joined_at=datetime.now(timezone.utc),
        )
        await self.member_repository.add(member)

        return created
