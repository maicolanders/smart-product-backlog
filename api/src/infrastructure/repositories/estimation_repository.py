import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.estimation import Estimation
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.services.effort_calculator import UNCERTAINTY
from src.infrastructure.database.models.estimation_model import EstimationModel
from src.infrastructure.repositories.factor_json import (
    factors_from_json,
    factors_to_json,
    questions_from_json,
    questions_to_json,
)


class SqlAlchemyEstimationRepository(EstimationRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def upsert(self, estimation: Estimation) -> Estimation:
        await self.session.execute(
            delete(EstimationModel).where(EstimationModel.story_id == estimation.story_id)
        )
        uncertainty = next(
            (f.value for f in estimation.factors if f.key == UNCERTAINTY), None
        )
        model = EstimationModel(
            id=estimation.id,
            story_id=estimation.story_id,
            effort=estimation.effort,
            uncertainty=uncertainty,
            factors=factors_to_json(estimation.factors),
            questions=questions_to_json(estimation.questions),
            confidence=estimation.confidence,
            story_points=estimation.story_points,
            needs_spike=estimation.needs_spike,
            adjusted_by_user=estimation.adjusted_by_user,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def get_by_story_id(self, story_id: str) -> Estimation | None:
        return (await self.get_by_story_ids([story_id])).get(story_id)

    async def get_by_story_ids(self, story_ids: list[str]) -> dict[str, Estimation]:
        parsed_ids = []
        for story_id in story_ids:
            try:
                parsed_ids.append(uuid.UUID(story_id))
            except (ValueError, AttributeError, TypeError):
                continue
        if not parsed_ids:
            return {}

        result = await self.session.execute(
            select(EstimationModel).where(EstimationModel.story_id.in_(parsed_ids))
        )
        return {
            str(model.story_id): self._to_domain(model)
            for model in result.scalars().all()
        }

    @staticmethod
    def _to_domain(model: EstimationModel) -> Estimation:
        return Estimation(
            id=model.id,
            story_id=model.story_id,
            factors=factors_from_json(model.factors),
            questions=questions_from_json(model.questions),
            confidence=model.confidence,
            effort=float(model.effort) if model.effort is not None else None,
            story_points=model.story_points,
            needs_spike=model.needs_spike,
            adjusted_by_user=model.adjusted_by_user,
        )
