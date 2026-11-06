from abc import ABC, abstractmethod

from src.domain.models.agent_config import AgentConfig


class AgentConfigRepositoryInterface(ABC):
    @abstractmethod
    async def create(self, config: AgentConfig) -> AgentConfig:
        pass

    @abstractmethod
    async def list_by_user(self, user_id: str) -> list[AgentConfig]:
        pass

    @abstractmethod
    async def get_by_id(self, config_id: str) -> AgentConfig | None:
        pass

    @abstractmethod
    async def update(self, config: AgentConfig) -> AgentConfig:
        pass

    @abstractmethod
    async def delete(self, config_id: str) -> None:
        pass

    @abstractmethod
    async def count_assigned_stories(self, config_id: str) -> int:
        """HU ya clasificadas (fuera de 'draft') que tienen a este agente
        como responsable."""
        pass
