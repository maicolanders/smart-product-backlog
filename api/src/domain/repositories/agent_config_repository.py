from abc import ABC, abstractmethod

from src.domain.models.agent_config import AgentConfig


class AgentConfigRepositoryInterface(ABC):
    @abstractmethod
    async def create(self, config: AgentConfig) -> AgentConfig:
        pass

    @abstractmethod
    async def list_by_project(self, project_id: str) -> list[AgentConfig]:
        pass
