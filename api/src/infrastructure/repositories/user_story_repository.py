import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.user_story import UserStory
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.infrastructure.database.models.user_story_model import UserStoryModel


class SqlAlchemyUserStoryRepository(UserStoryRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, story: UserStory) -> UserStory:
        model = UserStoryModel(
            id=story.id,
            epic_id=story.epic_id,
            assignee_id=story.assignee_id,
            agent_config_id=story.agent_config_id,
            role=story.role,
            need=story.need,
            benefit=story.benefit,
            acceptance_criteria=story.acceptance_criteria,
            story_type=story.story_type,
            status=story.status,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def get_by_id(self, story_id: str) -> UserStory | None:
        try:
            parsed_id = uuid.UUID(story_id)
        except (ValueError, AttributeError, TypeError):
            return None

        result = await self.session.execute(
            select(UserStoryModel).where(UserStoryModel.id == parsed_id)
        )
        model = result.scalar_one_or_none()
        return self._to_domain(model) if model else None

    async def list_by_epic_ids(self, epic_ids: list[str]) -> list[UserStory]:
        parsed_ids = []
        for epic_id in epic_ids:
            try:
                parsed_ids.append(uuid.UUID(epic_id))
            except (ValueError, AttributeError, TypeError):
                continue
        if not parsed_ids:
            return []

        result = await self.session.execute(
            select(UserStoryModel).where(UserStoryModel.epic_id.in_(parsed_ids))
        )
        return [self._to_domain(model) for model in result.scalars().all()]

    async def update(self, story: UserStory) -> UserStory:
        model = await self.session.get(UserStoryModel, story.id)
        if model is None:
            raise ValueError(f"Historia {story.id} no encontrada")
        model.role = story.role
        model.need = story.need
        model.benefit = story.benefit
        model.acceptance_criteria = story.acceptance_criteria
        model.story_type = story.story_type
        model.status = story.status
        model.assignee_id = story.assignee_id
        model.agent_config_id = story.agent_config_id
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def delete(self, story_id: str) -> None:
        model = await self.session.get(UserStoryModel, uuid.UUID(story_id))
        if model is not None:
            await self.session.delete(model)
            await self.session.commit()

    @staticmethod
    def _to_domain(model: UserStoryModel) -> UserStory:
        return UserStory(
            id=model.id,
            epic_id=model.epic_id,
            assignee_id=model.assignee_id,
            agent_config_id=model.agent_config_id,
            role=model.role,
            need=model.need,
            benefit=model.benefit,
            acceptance_criteria=list(model.acceptance_criteria or []),
            story_type=model.story_type,
            status=model.status,
        )
