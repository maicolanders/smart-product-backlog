from uuid import UUID

from src.domain.models.agent_config import AgentConfig
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)


class ListAgentConfigsUseCase:
    def __init__(self, agent_config_repository: AgentConfigRepositoryInterface):
        self.agent_config_repository = agent_config_repository

    async def execute(self, user_id: UUID) -> list[AgentConfig]:
        return await self.agent_config_repository.list_by_user(str(user_id))
