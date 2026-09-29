import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.project import Project
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.infrastructure.database.models.project_member_model import ProjectMemberModel
from src.infrastructure.database.models.project_model import ProjectModel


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

    async def list_by_user(self, user_id: str) -> list[Project]:
        try:
            parsed_id = uuid.UUID(user_id)
        except (ValueError, AttributeError, TypeError):
            return []

        result = await self.session.execute(
            select(ProjectModel)
            .join(ProjectMemberModel, ProjectMemberModel.project_id == ProjectModel.id)
            .where(ProjectMemberModel.user_id == parsed_id)
            .order_by(ProjectModel.created_at.desc())
        )
        return [self._to_domain(model) for model in result.scalars().all()]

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
