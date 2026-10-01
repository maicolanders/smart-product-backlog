import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.project_member import ProjectMember
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.infrastructure.database.models.project_member_model import ProjectMemberModel


class SqlAlchemyProjectMemberRepository(ProjectMemberRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, member: ProjectMember) -> ProjectMember:
        model = ProjectMemberModel(
            id=member.id,
            project_id=member.project_id,
            user_id=member.user_id,
            role_in_project=member.role_in_project,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def get_by_project_and_user(
        self, project_id: str, user_id: str
    ) -> ProjectMember | None:
        try:
            parsed_project_id = uuid.UUID(project_id)
            parsed_user_id = uuid.UUID(user_id)
        except (ValueError, AttributeError, TypeError):
            return None

        result = await self.session.execute(
            select(ProjectMemberModel).where(
                ProjectMemberModel.project_id == parsed_project_id,
                ProjectMemberModel.user_id == parsed_user_id,
            )
        )
        model = result.scalar_one_or_none()
        return self._to_domain(model) if model else None

    async def list_by_project(self, project_id: str) -> list[ProjectMember]:
        try:
            parsed_id = uuid.UUID(project_id)
        except (ValueError, AttributeError, TypeError):
            return []

        result = await self.session.execute(
            select(ProjectMemberModel).where(ProjectMemberModel.project_id == parsed_id)
        )
        return [self._to_domain(model) for model in result.scalars().all()]

    @staticmethod
    def _to_domain(model: ProjectMemberModel) -> ProjectMember:
        return ProjectMember(
            id=model.id,
            project_id=model.project_id,
            user_id=model.user_id,
            role_in_project=model.role_in_project,
            joined_at=model.joined_at,
        )
