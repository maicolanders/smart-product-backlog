import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.epic import Epic
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.infrastructure.database.models.epic_model import EpicModel


class SqlAlchemyEpicRepository(EpicRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, epic: Epic) -> Epic:
        model = EpicModel(
            id=epic.id,
            project_id=epic.project_id,
            title=epic.title,
            description=epic.description,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def get_by_id(self, epic_id: str) -> Epic | None:
        try:
            parsed_id = uuid.UUID(epic_id)
        except (ValueError, AttributeError, TypeError):
            return None

        result = await self.session.execute(
            select(EpicModel).where(EpicModel.id == parsed_id)
        )
        model = result.scalar_one_or_none()
        return self._to_domain(model) if model else None

    async def list_by_project(self, project_id: str) -> list[Epic]:
        try:
            parsed_id = uuid.UUID(project_id)
        except (ValueError, AttributeError, TypeError):
            return []

        result = await self.session.execute(
            select(EpicModel).where(EpicModel.project_id == parsed_id)
        )
        return [self._to_domain(model) for model in result.scalars().all()]

    async def update(self, epic: Epic) -> Epic:
        model = await self.session.get(EpicModel, epic.id)
        if model is None:
            raise ValueError(f"Epic {epic.id} no encontrada")
        model.title = epic.title
        model.description = epic.description
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def delete(self, epic_id: str) -> None:
        model = await self.session.get(EpicModel, uuid.UUID(epic_id))
        if model is not None:
            await self.session.delete(model)
            await self.session.commit()

    @staticmethod
    def _to_domain(model: EpicModel) -> Epic:
        return Epic(
            id=model.id,
            project_id=model.project_id,
            title=model.title,
            description=model.description,
        )
