from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.models.agent_config import AgentConfig
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.services.encryption import EncryptionServiceInterface


class CreateAgentConfigUseCase:
    def __init__(
        self,
        agent_config_repository: AgentConfigRepositoryInterface,
        encryption_service: EncryptionServiceInterface,
    ):
        self.agent_config_repository = agent_config_repository
        self.encryption_service = encryption_service

    async def execute(
        self,
        user_id: UUID,
        provider: str,
        model_name: str | None,
        base_url: str | None,
        api_key: str | None,
    ) -> AgentConfig:
        config = AgentConfig(
            id=uuid4(),
            user_id=user_id,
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
