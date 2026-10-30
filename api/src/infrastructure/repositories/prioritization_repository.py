import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.prioritization import Prioritization
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
)
from src.infrastructure.database.models.prioritization_model import PrioritizationModel
from src.infrastructure.repositories.factor_json import (
    factors_from_json,
    factors_to_json,
    questions_from_json,
    questions_to_json,
)


class SqlAlchemyPrioritizationRepository(PrioritizationRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def upsert_many(self, prioritizations: list[Prioritization]) -> None:
        if not prioritizations:
            return
        await self.session.execute(
            delete(PrioritizationModel).where(
                PrioritizationModel.story_id.in_([p.story_id for p in prioritizations])
            )
        )
        self.session.add_all(
            PrioritizationModel(
                id=p.id,
                story_id=p.story_id,
                method=p.method,
                score=p.score,
                priority=p.priority,
                factors=factors_to_json(p.factors),
                moscow=p.moscow,
                moscow_justification=p.moscow_justification,
                questions=questions_to_json(p.questions),
                confidence=p.confidence,
                adjusted_by_user=p.adjusted_by_user,
            )
            for p in prioritizations
        )
        await self.session.commit()

    async def get_by_story_ids(self, story_ids: list[str]) -> dict[str, Prioritization]:
        parsed_ids = []
        for story_id in story_ids:
            try:
                parsed_ids.append(uuid.UUID(story_id))
            except (ValueError, AttributeError, TypeError):
                continue
        if not parsed_ids:
            return {}

        result = await self.session.execute(
            select(PrioritizationModel).where(PrioritizationModel.story_id.in_(parsed_ids))
        )
        return {
            str(model.story_id): self._to_domain(model)
            for model in result.scalars().all()
        }

    @staticmethod
    def _to_domain(model: PrioritizationModel) -> Prioritization:
        return Prioritization(
            id=model.id,
            story_id=model.story_id,
            method=model.method,
            factors=factors_from_json(model.factors),
            moscow=model.moscow,
            moscow_justification=model.moscow_justification,
            questions=questions_from_json(model.questions),
            confidence=model.confidence,
            score=float(model.score) if model.score is not None else None,
            priority=model.priority,
            adjusted_by_user=model.adjusted_by_user,
        )
