import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.agent_config import AgentConfig
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.infrastructure.database.models.agent_config_model import AgentConfigModel


class SqlAlchemyAgentConfigRepository(AgentConfigRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, config: AgentConfig) -> AgentConfig:
        model = AgentConfigModel(
            id=config.id,
            project_id=config.project_id,
            provider=config.provider,
            model_name=config.model_name,
            base_url=config.base_url,
            api_key_encrypted=config.api_key_encrypted,
            is_active=config.is_active,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def list_by_project(self, project_id: str) -> list[AgentConfig]:
        try:
            parsed_id = uuid.UUID(project_id)
        except (ValueError, AttributeError, TypeError):
            return []

        result = await self.session.execute(
            select(AgentConfigModel)
            .where(AgentConfigModel.project_id == parsed_id)
            .order_by(AgentConfigModel.created_at.desc())
        )
        return [self._to_domain(model) for model in result.scalars().all()]

    @staticmethod
    def _to_domain(model: AgentConfigModel) -> AgentConfig:
        return AgentConfig(
            id=model.id,
            project_id=model.project_id,
            provider=model.provider,
            model_name=model.model_name,
            base_url=model.base_url,
            api_key_encrypted=model.api_key_encrypted,
            is_active=model.is_active,
            created_at=model.created_at,
        )
