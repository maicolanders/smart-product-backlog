"""Inyección de dependencias del módulo Scrum (sprints, ceremonias, métricas)."""

from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.use_cases.get_final_backlog import GetFinalBacklogUseCase
from src.application.use_cases.get_scrum_metrics import GetScrumMetricsUseCase
from src.application.use_cases.manage_sprints import (
    CloseSprintUseCase,
    CreateSprintUseCase,
    DeleteSprintUseCase,
    GetScrumOverviewUseCase,
    GetSprintBoardUseCase,
    StartSprintUseCase,
    UpdateSprintItemUseCase,
)
from src.application.use_cases.record_ceremonies import (
    AddRetroItemUseCase,
    CreateDefectUseCase,
    DeleteRetroItemUseCase,
    GetDailyUseCase,
    GetRetroUseCase,
    ListDefectsUseCase,
    SaveCeremonyNotesUseCase,
    SaveDailyEntryUseCase,
    SaveHealthCheckUseCase,
    UpdateDefectUseCase,
    UpdateRetroItemUseCase,
)
from src.domain.models.user import User
from src.domain.repositories.ceremony_repository import CeremonyRepositoryInterface
from src.domain.repositories.defect_repository import DefectRepositoryInterface
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.sprint_repository import SprintRepositoryInterface
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.infrastructure.repositories.ceremony_repository import SqlAlchemyCeremonyRepository
from src.infrastructure.repositories.defect_repository import SqlAlchemyDefectRepository
from src.infrastructure.repositories.sprint_repository import SqlAlchemySprintRepository
from src.presentation.dependencies import (
    get_current_user,
    get_get_final_backlog_use_case,
    get_project_member_repository,
    get_session,
    get_user_repository,
)


async def require_project_member(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    member_repository: ProjectMemberRepositoryInterface = Depends(get_project_member_repository),
) -> User:
    """Solo los miembros del proyecto consultan o registran sus ceremonias."""
    member = await member_repository.get_by_project_and_user(
        str(project_id), str(current_user.id)
    )
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="No eres miembro de este proyecto"
        )
    return current_user


def get_sprint_repository(
    session: AsyncSession = Depends(get_session),
) -> SprintRepositoryInterface:
    return SqlAlchemySprintRepository(session)


def get_ceremony_repository(
    session: AsyncSession = Depends(get_session),
) -> CeremonyRepositoryInterface:
    return SqlAlchemyCeremonyRepository(session)


def get_defect_repository(
    session: AsyncSession = Depends(get_session),
) -> DefectRepositoryInterface:
    return SqlAlchemyDefectRepository(session)


SprintRepo = Depends(get_sprint_repository)
CeremonyRepo = Depends(get_ceremony_repository)
DefectRepo = Depends(get_defect_repository)
FinalBacklog = Depends(get_get_final_backlog_use_case)
MemberRepo = Depends(get_project_member_repository)
UserRepo = Depends(get_user_repository)


# ---- Sprints ----


def get_scrum_overview_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    backlog: GetFinalBacklogUseCase = FinalBacklog,
) -> GetScrumOverviewUseCase:
    return GetScrumOverviewUseCase(sprints, backlog)


def get_create_sprint_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
    backlog: GetFinalBacklogUseCase = FinalBacklog,
) -> CreateSprintUseCase:
    return CreateSprintUseCase(sprints, ceremonies, backlog)


def get_delete_sprint_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
) -> DeleteSprintUseCase:
    return DeleteSprintUseCase(sprints)


def get_start_sprint_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
) -> StartSprintUseCase:
    return StartSprintUseCase(sprints)


def get_close_sprint_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
) -> CloseSprintUseCase:
    return CloseSprintUseCase(sprints)


def get_sprint_board_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
    backlog: GetFinalBacklogUseCase = FinalBacklog,
    members: ProjectMemberRepositoryInterface = MemberRepo,
    users: UserRepositoryInterface = UserRepo,
) -> GetSprintBoardUseCase:
    return GetSprintBoardUseCase(sprints, ceremonies, backlog, members, users)


def get_update_sprint_item_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
) -> UpdateSprintItemUseCase:
    return UpdateSprintItemUseCase(sprints)


# ---- Ceremonias ----


def get_daily_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
    members: ProjectMemberRepositoryInterface = MemberRepo,
    users: UserRepositoryInterface = UserRepo,
) -> GetDailyUseCase:
    return GetDailyUseCase(sprints, ceremonies, members, users)


def get_save_daily_entry_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
) -> SaveDailyEntryUseCase:
    return SaveDailyEntryUseCase(sprints, ceremonies)


def get_save_ceremony_notes_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
) -> SaveCeremonyNotesUseCase:
    return SaveCeremonyNotesUseCase(sprints, ceremonies)


def get_retro_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
    members: ProjectMemberRepositoryInterface = MemberRepo,
    users: UserRepositoryInterface = UserRepo,
) -> GetRetroUseCase:
    return GetRetroUseCase(sprints, ceremonies, members, users)


def get_add_retro_item_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
) -> AddRetroItemUseCase:
    return AddRetroItemUseCase(sprints, ceremonies)


def get_update_retro_item_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
) -> UpdateRetroItemUseCase:
    return UpdateRetroItemUseCase(sprints, ceremonies)


def get_delete_retro_item_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
) -> DeleteRetroItemUseCase:
    return DeleteRetroItemUseCase(sprints, ceremonies)


def get_save_health_check_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
) -> SaveHealthCheckUseCase:
    return SaveHealthCheckUseCase(sprints, ceremonies)


# ---- Defectos ----


def get_list_defects_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    defects: DefectRepositoryInterface = DefectRepo,
) -> ListDefectsUseCase:
    return ListDefectsUseCase(sprints, defects)


def get_create_defect_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    defects: DefectRepositoryInterface = DefectRepo,
) -> CreateDefectUseCase:
    return CreateDefectUseCase(sprints, defects)


def get_update_defect_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    defects: DefectRepositoryInterface = DefectRepo,
) -> UpdateDefectUseCase:
    return UpdateDefectUseCase(sprints, defects)


# ---- Métricas ----


def get_scrum_metrics_use_case(
    sprints: SprintRepositoryInterface = SprintRepo,
    ceremonies: CeremonyRepositoryInterface = CeremonyRepo,
    defects: DefectRepositoryInterface = DefectRepo,
    backlog: GetFinalBacklogUseCase = FinalBacklog,
    members: ProjectMemberRepositoryInterface = MemberRepo,
    users: UserRepositoryInterface = UserRepo,
) -> GetScrumMetricsUseCase:
    return GetScrumMetricsUseCase(sprints, ceremonies, defects, backlog, members, users)
