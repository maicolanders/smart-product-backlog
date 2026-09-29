from abc import ABC, abstractmethod

from src.domain.models.team_project import TeamProject


class TeamProjectRepositoryInterface(ABC):
    @abstractmethod
    async def create(self, team_project: TeamProject) -> TeamProject:
        pass
