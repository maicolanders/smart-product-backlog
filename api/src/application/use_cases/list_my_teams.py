from uuid import UUID

from src.domain.models.team import Team
from src.domain.repositories.team_repository import TeamRepositoryInterface


class ListMyTeamsUseCase:
    def __init__(self, team_repository: TeamRepositoryInterface):
        self.team_repository = team_repository

    async def execute(self, user_id: UUID) -> list[Team]:
        return await self.team_repository.list_by_user(str(user_id))
