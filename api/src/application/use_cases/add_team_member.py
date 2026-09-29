from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.team_member import TeamMember
from src.domain.repositories.team_member_repository import (
    TeamMemberRepositoryInterface,
)
from src.domain.repositories.team_repository import TeamRepositoryInterface
from src.domain.repositories.user_repository import UserRepositoryInterface


class AddTeamMemberUseCase:
    def __init__(
        self,
        team_repository: TeamRepositoryInterface,
        member_repository: TeamMemberRepositoryInterface,
        user_repository: UserRepositoryInterface,
    ):
        self.team_repository = team_repository
        self.member_repository = member_repository
        self.user_repository = user_repository

    async def execute(self, team_id: UUID, email: str, role: str) -> TeamMember:
        team = await self.team_repository.get_by_id(str(team_id))
        if not team:
            raise EntityNotFoundException(f"Equipo {team_id} no encontrado")

        user = await self.user_repository.get_by_email(email)
        if not user:
            raise EntityNotFoundException(
                f"No existe ninguna cuenta registrada con el correo {email}"
            )

        existing = await self.member_repository.get_by_team_and_user(
            str(team_id), str(user.id)
        )
        if existing:
            raise BusinessRuleViolationException(
                f"{email} ya es parte de este equipo"
            )

        member = TeamMember(
            id=uuid4(),
            team_id=team_id,
            user_id=user.id,
            role=role,
            joined_at=datetime.now(timezone.utc),
        )
        return await self.member_repository.add(member)
