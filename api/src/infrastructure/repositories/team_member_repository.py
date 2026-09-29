import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.team_member import TeamMember
from src.domain.repositories.team_member_repository import (
    TeamMemberRepositoryInterface,
)
from src.infrastructure.database.models.team_member_model import TeamMemberModel


class SqlAlchemyTeamMemberRepository(TeamMemberRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, member: TeamMember) -> TeamMember:
        model = TeamMemberModel(
            id=member.id,
            team_id=member.team_id,
            user_id=member.user_id,
            role=member.role,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def list_by_team(self, team_id: str) -> list[TeamMember]:
        try:
            parsed_id = uuid.UUID(team_id)
        except (ValueError, AttributeError, TypeError):
            return []

        result = await self.session.execute(
            select(TeamMemberModel)
            .where(TeamMemberModel.team_id == parsed_id)
            .order_by(TeamMemberModel.joined_at.asc())
        )
        return [self._to_domain(model) for model in result.scalars().all()]

    async def get_by_team_and_user(
        self, team_id: str, user_id: str
    ) -> TeamMember | None:
        try:
            parsed_team_id = uuid.UUID(team_id)
            parsed_user_id = uuid.UUID(user_id)
        except (ValueError, AttributeError, TypeError):
            return None

        result = await self.session.execute(
            select(TeamMemberModel).where(
                TeamMemberModel.team_id == parsed_team_id,
                TeamMemberModel.user_id == parsed_user_id,
            )
        )
        model = result.scalar_one_or_none()
        return self._to_domain(model) if model else None

    @staticmethod
    def _to_domain(model: TeamMemberModel) -> TeamMember:
        return TeamMember(
            id=model.id,
            team_id=model.team_id,
            user_id=model.user_id,
            role=model.role,
            joined_at=model.joined_at,
        )
