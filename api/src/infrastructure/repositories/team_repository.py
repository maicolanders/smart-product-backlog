import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.team import Team
from src.domain.repositories.team_repository import TeamRepositoryInterface
from src.infrastructure.database.models.team_member_model import TeamMemberModel
from src.infrastructure.database.models.team_model import TeamModel


class SqlAlchemyTeamRepository(TeamRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, team: Team) -> Team:
        model = TeamModel(id=team.id, name=team.name, description=team.description)
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def get_by_id(self, team_id: str) -> Team | None:
        try:
            parsed_id = uuid.UUID(team_id)
        except (ValueError, AttributeError, TypeError):
            return None

        result = await self.session.execute(
            select(TeamModel).where(TeamModel.id == parsed_id)
        )
        model = result.scalar_one_or_none()
        return self._to_domain(model) if model else None

    async def list_by_user(self, user_id: str) -> list[Team]:
        try:
            parsed_id = uuid.UUID(user_id)
        except (ValueError, AttributeError, TypeError):
            return []

        result = await self.session.execute(
            select(TeamModel)
            .join(TeamMemberModel, TeamMemberModel.team_id == TeamModel.id)
            .where(TeamMemberModel.user_id == parsed_id)
            .order_by(TeamModel.created_at.desc())
        )
        return [self._to_domain(model) for model in result.scalars().all()]

    @staticmethod
    def _to_domain(model: TeamModel) -> Team:
        return Team(
            id=model.id,
            name=model.name,
            description=model.description,
            created_at=model.created_at,
        )
