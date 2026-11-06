import uuid

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.agent_config import AgentConfig
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.infrastructure.database.models.agent_config_model import AgentConfigModel
from src.infrastructure.database.models.user_story_model import UserStoryModel


class SqlAlchemyAgentConfigRepository(AgentConfigRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, config: AgentConfig) -> AgentConfig:
        model = AgentConfigModel(
            id=config.id,
            user_id=config.user_id,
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

    async def list_by_user(self, user_id: str) -> list[AgentConfig]:
        try:
            parsed_id = uuid.UUID(user_id)
        except (ValueError, AttributeError, TypeError):
            return []

        result = await self.session.execute(
            select(AgentConfigModel)
            .where(AgentConfigModel.user_id == parsed_id)
            .order_by(AgentConfigModel.created_at.desc())
        )
        return [self._to_domain(model) for model in result.scalars().all()]

    async def get_by_id(self, config_id: str) -> AgentConfig | None:
        try:
            parsed_id = uuid.UUID(config_id)
        except (ValueError, AttributeError, TypeError):
            return None
        model = await self.session.get(AgentConfigModel, parsed_id)
        return self._to_domain(model) if model else None

    async def update(self, config: AgentConfig) -> AgentConfig:
        model = await self.session.get(AgentConfigModel, config.id)
        model.is_active = config.is_active
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def delete(self, config_id: str) -> None:
        await self.session.execute(
            delete(AgentConfigModel).where(AgentConfigModel.id == uuid.UUID(config_id))
        )
        await self.session.commit()

    async def count_assigned_stories(self, config_id: str) -> int:
        return (
            await self.session.execute(
                select(func.count(UserStoryModel.id)).where(
                    UserStoryModel.agent_config_id == uuid.UUID(config_id),
                    UserStoryModel.status != "draft",
                )
            )
        ).scalar_one()

    @staticmethod
    def _to_domain(model: AgentConfigModel) -> AgentConfig:
        return AgentConfig(
            id=model.id,
            user_id=model.user_id,
            provider=model.provider,
            model_name=model.model_name,
            base_url=model.base_url,
            api_key_encrypted=model.api_key_encrypted,
            is_active=model.is_active,
            created_at=model.created_at,
        )
