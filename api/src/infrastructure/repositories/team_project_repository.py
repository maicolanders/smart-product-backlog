from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.team_project import TeamProject
from src.domain.repositories.team_project_repository import (
    TeamProjectRepositoryInterface,
)
from src.infrastructure.database.models.team_project_model import TeamProjectModel


class SqlAlchemyTeamProjectRepository(TeamProjectRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, team_project: TeamProject) -> TeamProject:
        model = TeamProjectModel(
            id=team_project.id,
            team_id=team_project.team_id,
            project_id=team_project.project_id,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return TeamProject(
            id=model.id, team_id=model.team_id, project_id=model.project_id
        )
