"""Piezas comunes de los casos de uso Scrum."""

from datetime import UTC, date, datetime
from uuid import UUID

from src.application.use_cases.get_final_backlog import GetFinalBacklogUseCase
from src.application.use_cases.get_smart_backlog import SmartBacklog
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.sprint import PLANNED, Sprint
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.sprint_repository import SprintRepositoryInterface
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.domain.services.backlog_consolidator import BacklogItem


def utc_now() -> datetime:
    return datetime.now(UTC)


def utc_today() -> date:
    return utc_now().date()


async def get_project_sprint(
    repository: SprintRepositoryInterface, project_id: UUID, sprint_id: UUID
) -> Sprint:
    sprint = await repository.get_by_id(str(sprint_id))
    if not sprint or sprint.project_id != project_id:
        raise EntityNotFoundException(f"Sprint {sprint_id} no encontrado")
    return sprint


def ensure_started(sprint: Sprint) -> None:
    if sprint.status == PLANNED:
        raise BusinessRuleViolationException(
            "El sprint aún no inicia. Inícialo para registrar sus ceremonias."
        )


def index_backlog(backlog: SmartBacklog) -> dict[UUID, BacklogItem]:
    """HU del backlog final indexadas por id."""
    return {item.story.id: item for group in backlog.epics for item in group.items}


async def load_backlog_items(
    get_final_backlog: GetFinalBacklogUseCase, project_id: UUID
) -> dict[UUID, BacklogItem]:
    return index_backlog(await get_final_backlog.execute(project_id))


async def load_member_names(
    member_repository: ProjectMemberRepositoryInterface,
    user_repository: UserRepositoryInterface,
    project_id: UUID,
) -> dict[UUID, str]:
    names: dict[UUID, str] = {}
    for member in await member_repository.list_by_project(str(project_id)):
        user = await user_repository.get_by_id(str(member.user_id))
        if user:
            names[user.id] = f"{user.first_name} {user.last_name}".strip()
    return names
