import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.source import Source
from src.domain.repositories.source_repository import SourceRepositoryInterface
from src.infrastructure.database.models.source_model import SourceModel


class SqlAlchemySourceRepository(SourceRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, source: Source) -> Source:
        model = SourceModel(
            id=source.id,
            project_id=source.project_id,
            uploaded_by=source.uploaded_by,
            type=source.type,
            file_name=source.file_name,
            storage_path=source.storage_path,
            status=source.status,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def list_by_project(self, project_id: str) -> list[Source]:
        try:
            parsed_id = uuid.UUID(project_id)
        except (ValueError, AttributeError, TypeError):
            return []

        result = await self.session.execute(
            select(SourceModel)
            .where(SourceModel.project_id == parsed_id)
            .order_by(SourceModel.created_at.desc())
        )
        return [self._to_domain(model) for model in result.scalars().all()]

    async def update_status(self, source_id: str, status: str) -> Source:
        model = await self.session.get(SourceModel, uuid.UUID(source_id))
        if model is None:
            raise ValueError(f"Fuente {source_id} no encontrada")
        model.status = status
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    @staticmethod
    def _to_domain(model: SourceModel) -> Source:
        return Source(
            id=model.id,
            project_id=model.project_id,
            uploaded_by=model.uploaded_by,
            type=model.type,
            file_name=model.file_name,
            storage_path=model.storage_path,
            status=model.status,
            created_at=model.created_at,
        )
