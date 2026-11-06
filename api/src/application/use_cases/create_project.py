from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.application.use_cases.prioritization_support import METHOD_SETTING
from src.domain.exceptions import EntityNotFoundException
from src.domain.models.project import Project
from src.domain.models.project_member import ProjectMember
from src.domain.models.team_project import TeamProject
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.team_member_repository import (
    TeamMemberRepositoryInterface,
)
from src.domain.repositories.team_project_repository import (
    TeamProjectRepositoryInterface,
)
from src.domain.repositories.team_repository import TeamRepositoryInterface
from src.domain.services.project_templates import find_template

OWNER_ROLE = "owner"


class CreateProjectUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        member_repository: ProjectMemberRepositoryInterface,
        team_repository: TeamRepositoryInterface,
        team_member_repository: TeamMemberRepositoryInterface,
        team_project_repository: TeamProjectRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.member_repository = member_repository
        self.team_repository = team_repository
        self.team_member_repository = team_member_repository
        self.team_project_repository = team_project_repository

    async def execute(
        self,
        created_by_user_id: UUID,
        name: str | None,
        description: str | None,
        project_type: str | None,
        team_id: UUID | None = None,
        template_key: str | None = None,
    ) -> Project:
        settings = {}
        if template_key is not None:
            template = find_template(template_key)
            if not template:
                raise EntityNotFoundException(f"Plantilla {template_key} no encontrada")
            project_type = project_type or template.project_type
            settings = {METHOD_SETTING: template.prioritization_method, "template": template.key}

        team = None
        if team_id is not None:
            team = await self.team_repository.get_by_id(str(team_id))
            if not team:
                raise EntityNotFoundException(f"Equipo {team_id} no encontrado")

        project = Project(
            id=uuid4(),
            name=name.strip() if name and name.strip() else "Proyecto sin título",
            description=description,
            project_type=project_type,
            created_at=datetime.now(timezone.utc),
            settings=settings,
        )
        created = await self.project_repository.create(project)

        await self.member_repository.add(
            ProjectMember(
                id=uuid4(),
                project_id=created.id,
                user_id=created_by_user_id,
                role_in_project=OWNER_ROLE,
                joined_at=datetime.now(timezone.utc),
            )
        )

        if team is not None:
            await self.team_project_repository.create(
                TeamProject(id=uuid4(), team_id=team.id, project_id=created.id)
            )

            team_members = await self.team_member_repository.list_by_team(
                str(team.id)
            )
            for team_member in team_members:
                if team_member.user_id == created_by_user_id:
                    continue  # ya se agregó arriba como owner
                existing = await self.member_repository.get_by_project_and_user(
                    str(created.id), str(team_member.user_id)
                )
                if existing:
                    continue
                await self.member_repository.add(
                    ProjectMember(
                        id=uuid4(),
                        project_id=created.id,
                        user_id=team_member.user_id,
                        role_in_project=team_member.role,
                        joined_at=datetime.now(timezone.utc),
                    )
                )

        return created
