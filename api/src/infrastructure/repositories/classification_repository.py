import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.classification import Classification
from src.domain.repositories.classification_repository import (
    ClassificationRepositoryInterface,
)
from src.infrastructure.database.models.classification_model import ClassificationModel


class SqlAlchemyClassificationRepository(ClassificationRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def upsert(self, classification: Classification) -> Classification:
        await self.session.execute(
            delete(ClassificationModel).where(
                ClassificationModel.story_id == classification.story_id
            )
        )
        model = ClassificationModel(
            id=classification.id,
            story_id=classification.story_id,
            type=classification.type,
            justification=classification.justification,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def get_by_story_ids(self, story_ids: list[str]) -> dict[str, Classification]:
        parsed_ids = []
        for story_id in story_ids:
            try:
                parsed_ids.append(uuid.UUID(story_id))
            except (ValueError, AttributeError, TypeError):
                continue
        if not parsed_ids:
            return {}

        result = await self.session.execute(
            select(ClassificationModel).where(ClassificationModel.story_id.in_(parsed_ids))
        )
        return {
            str(model.story_id): self._to_domain(model)
            for model in result.scalars().all()
        }

    @staticmethod
    def _to_domain(model: ClassificationModel) -> Classification:
        return Classification(
            id=model.id,
            story_id=model.story_id,
            type=model.type,
            justification=model.justification,
        )
