from uuid import UUID

from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.agent_config import AgentConfig
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)


async def _get_own_config(
    repository: AgentConfigRepositoryInterface, user_id: UUID, config_id: UUID
) -> AgentConfig:
    """Un usuario solo puede gestionar sus propios agentes; los ajenos se
    tratan como inexistentes para no revelar que existen."""
    config = await repository.get_by_id(str(config_id))
    if not config or config.user_id != user_id:
        raise EntityNotFoundException(f"Agente {config_id} no encontrado")
    return config


class SetAgentConfigActiveUseCase:
    """Un agente inactivo conserva su configuración y su API key, pero no se
    usa en ninguna llamada a la IA (p. ej. si la key venció)."""

    def __init__(self, agent_config_repository: AgentConfigRepositoryInterface):
        self.agent_config_repository = agent_config_repository

    async def execute(self, user_id: UUID, config_id: UUID, is_active: bool) -> AgentConfig:
        config = await _get_own_config(self.agent_config_repository, user_id, config_id)
        config.is_active = is_active
        return await self.agent_config_repository.update(config)


class DeleteAgentConfigUseCase:
    """Elimina el agente y su API key cifrada."""

    def __init__(self, agent_config_repository: AgentConfigRepositoryInterface):
        self.agent_config_repository = agent_config_repository

    async def execute(self, user_id: UUID, config_id: UUID) -> None:
        await _get_own_config(self.agent_config_repository, user_id, config_id)
        # Desde la etapa 2 toda HU exige un responsable: quitarle su agente
        # la dejaría inválida.
        assigned = await self.agent_config_repository.count_assigned_stories(str(config_id))
        if assigned:
            raise BusinessRuleViolationException(
                f"Este agente es el responsable de {assigned} historia(s) ya clasificada(s), "
                "así que no se puede eliminar. Inactívalo para que deje de usarse."
            )
        await self.agent_config_repository.delete(str(config_id))
