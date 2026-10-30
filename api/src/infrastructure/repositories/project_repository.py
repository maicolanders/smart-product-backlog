import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.project import Project
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.infrastructure.database.models.project_member_model import ProjectMemberModel
from src.infrastructure.database.models.project_model import ProjectModel
from src.infrastructure.database.models.source_model import SourceModel


class SqlAlchemyProjectRepository(ProjectRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, project: Project) -> Project:
        model = ProjectModel(
            id=project.id,
            name=project.name,
            description=project.description,
            project_type=project.project_type,
            settings=project.settings,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def get_by_id(self, project_id: str) -> Project | None:
        try:
            parsed_id = uuid.UUID(project_id)
        except (ValueError, AttributeError, TypeError):
            return None

        result = await self.session.execute(
            select(ProjectModel).where(ProjectModel.id == parsed_id)
        )
        model = result.scalar_one_or_none()
        return self._to_domain(model) if model else None

    async def update_settings(self, project_id: str, settings: dict) -> Project:
        model = await self.session.get(ProjectModel, uuid.UUID(project_id))
        # Se asigna un dict nuevo para que SQLAlchemy detecte el cambio en el JSONB.
        model.settings = dict(settings)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def list_by_user(
        self,
        user_id: str,
        search: str | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[list[tuple[Project, int, int, str]], int]:
        try:
            parsed_id = uuid.UUID(user_id)
        except (ValueError, AttributeError, TypeError):
            return [], 0

        base_query = (
            select(ProjectModel, ProjectMemberModel.role_in_project)
            .join(ProjectMemberModel, ProjectMemberModel.project_id == ProjectModel.id)
            .where(ProjectMemberModel.user_id == parsed_id)
        )
        if search:
            like = f"%{search}%"
            base_query = base_query.where(
                or_(ProjectModel.name.ilike(like), ProjectModel.description.ilike(like))
            )

        total = (
            await self.session.execute(
                select(func.count()).select_from(base_query.subquery())
            )
        ).scalar_one()

        paged_query = (
            base_query.order_by(ProjectModel.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        rows = (await self.session.execute(paged_query)).all()

        project_ids = [model.id for model, _ in rows]
        member_counts: dict[uuid.UUID, int] = {}
        source_counts: dict[uuid.UUID, int] = {}
        if project_ids:
            member_counts = dict(
                (
                    await self.session.execute(
                        select(
                            ProjectMemberModel.project_id, func.count(ProjectMemberModel.id)
                        )
                        .where(ProjectMemberModel.project_id.in_(project_ids))
                        .group_by(ProjectMemberModel.project_id)
                    )
                ).all()
            )
            source_counts = dict(
                (
                    await self.session.execute(
                        select(SourceModel.project_id, func.count(SourceModel.id))
                        .where(SourceModel.project_id.in_(project_ids))
                        .group_by(SourceModel.project_id)
                    )
                ).all()
            )

        return (
            [
                (
                    self._to_domain(model),
                    member_counts.get(model.id, 0),
                    source_counts.get(model.id, 0),
                    role,
                )
                for model, role in rows
            ],
            total,
        )

    @staticmethod
    def _to_domain(model: ProjectModel) -> Project:
        return Project(
            id=model.id,
            name=model.name,
            description=model.description,
            project_type=model.project_type,
            settings=model.settings,
            created_at=model.created_at,
        )
