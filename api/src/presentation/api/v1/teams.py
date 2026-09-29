from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from src.application.dtos.team import (
    AddTeamMemberRequestDTO,
    CreateTeamRequestDTO,
    TeamDetailResponseDTO,
    TeamMemberResponseDTO,
    TeamResponseDTO,
)
from src.application.use_cases.add_team_member import AddTeamMemberUseCase
from src.application.use_cases.create_team import CreateTeamUseCase
from src.application.use_cases.get_team_detail import GetTeamDetailUseCase
from src.application.use_cases.list_my_teams import ListMyTeamsUseCase
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.team import Team
from src.domain.models.team_member import TeamMember
from src.domain.models.user import User
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.presentation.dependencies import (
    get_add_team_member_use_case,
    get_create_team_use_case,
    get_current_user,
    get_list_my_teams_use_case,
    get_team_detail_use_case,
    get_user_repository,
)

router = APIRouter(prefix="/teams", tags=["Teams"])


def _to_team_response(team: Team) -> TeamResponseDTO:
    return TeamResponseDTO(
        id=str(team.id),
        name=team.name,
        description=team.description,
        created_at=team.created_at,
    )


def _to_member_response(member: TeamMember, user: User) -> TeamMemberResponseDTO:
    return TeamMemberResponseDTO(
        id=str(member.id),
        user_id=str(user.id),
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        role=member.role,
        joined_at=member.joined_at,
    )


@router.post("", response_model=TeamResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_team(
    payload: CreateTeamRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: CreateTeamUseCase = Depends(get_create_team_use_case),
):
    team = await use_case.execute(
        created_by_user_id=current_user.id,
        name=payload.name,
        description=payload.description,
        creator_role=payload.creator_role,
    )
    return _to_team_response(team)


@router.get("", response_model=list[TeamResponseDTO])
async def list_my_teams(
    current_user: User = Depends(get_current_user),
    use_case: ListMyTeamsUseCase = Depends(get_list_my_teams_use_case),
):
    teams = await use_case.execute(current_user.id)
    return [_to_team_response(team) for team in teams]


@router.get("/{team_id}", response_model=TeamDetailResponseDTO)
async def get_team(
    team_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: GetTeamDetailUseCase = Depends(get_team_detail_use_case),
):
    try:
        team, members_with_users = await use_case.execute(team_id)
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    response = _to_team_response(team)
    return TeamDetailResponseDTO(
        **response.model_dump(),
        members=[
            _to_member_response(member, user) for member, user in members_with_users
        ],
    )


@router.post(
    "/{team_id}/members",
    response_model=TeamMemberResponseDTO,
    status_code=status.HTTP_201_CREATED,
)
async def add_team_member(
    team_id: UUID,
    payload: AddTeamMemberRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: AddTeamMemberUseCase = Depends(get_add_team_member_use_case),
    user_repository: UserRepositoryInterface = Depends(get_user_repository),
):
    try:
        member = await use_case.execute(
            team_id=team_id, email=payload.email, role=payload.role
        )
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except BusinessRuleViolationException as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc

    user = await user_repository.get_by_id(str(member.user_id))
    assert user is not None  # el use case ya confirmó que el usuario existe
    return _to_member_response(member, user)
