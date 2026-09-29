from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.agent_config import AgentConfig
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface


class ListAgentConfigsUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        agent_config_repository: AgentConfigRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.agent_config_repository = agent_config_repository

    async def execute(self, project_id: UUID) -> list[AgentConfig]:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        return await self.agent_config_repository.list_by_project(str(project_id))
