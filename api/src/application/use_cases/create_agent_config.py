from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.agent_config import AgentConfig
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.services.encryption import EncryptionServiceInterface


class CreateAgentConfigUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        agent_config_repository: AgentConfigRepositoryInterface,
        encryption_service: EncryptionServiceInterface,
    ):
        self.project_repository = project_repository
        self.agent_config_repository = agent_config_repository
        self.encryption_service = encryption_service

    async def execute(
        self,
        project_id: UUID,
        provider: str,
        model_name: str | None,
        base_url: str | None,
        api_key: str | None,
    ) -> AgentConfig:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        config = AgentConfig(
            id=uuid4(),
            project_id=project_id,
            provider=provider,
            model_name=model_name,
            base_url=base_url,
            api_key_encrypted=(
                self.encryption_service.encrypt(api_key) if api_key else None
            ),
            is_active=True,
            created_at=datetime.now(timezone.utc),
        )
        return await self.agent_config_repository.create(config)
