from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.defect import Defect
from src.domain.repositories.defect_repository import DefectRepositoryInterface
from src.infrastructure.database.models.defect_model import DefectModel
from src.infrastructure.repositories.scrum_ids import parse_id, parse_ids


class SqlAlchemyDefectRepository(DefectRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, defect: Defect) -> Defect:
        model = DefectModel(
            id=defect.id,
            sprint_id=defect.sprint_id,
            story_id=defect.story_id,
            title=defect.title,
            severity=defect.severity,
            escaped=defect.escaped,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def get_by_id(self, defect_id: str) -> Defect | None:
        parsed = parse_id(defect_id)
        model = await self.session.get(DefectModel, parsed) if parsed else None
        return self._to_domain(model) if model else None

    async def update(self, defect: Defect) -> Defect:
        model = await self.session.get(DefectModel, defect.id)
        model.escaped = defect.escaped
        model.resolved_at = defect.resolved_at
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def list_by_sprints(self, sprint_ids: list[str]) -> list[Defect]:
        parsed = parse_ids(sprint_ids)
        if not parsed:
            return []
        result = await self.session.execute(
            select(DefectModel)
            .where(DefectModel.sprint_id.in_(parsed))
            .order_by(DefectModel.created_at)
        )
        return [self._to_domain(model) for model in result.scalars().all()]

    @staticmethod
    def _to_domain(model: DefectModel) -> Defect:
        return Defect(
            id=model.id,
            sprint_id=model.sprint_id,
            story_id=model.story_id,
            title=model.title,
            severity=model.severity,
            escaped=model.escaped,
            created_at=model.created_at,
            resolved_at=model.resolved_at,
        )
