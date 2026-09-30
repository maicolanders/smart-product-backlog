from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from src.application.dtos.backlog import (
    AnalyzeProjectRequestDTO,
    BacklogResponseDTO,
    EpicResponseDTO,
    PipelineStageResponseDTO,
    PipelineStatusResponseDTO,
    UpdateEpicRequestDTO,
    UpdateUserStoryRequestDTO,
    UserStoryResponseDTO,
    ValidateStageRequestDTO,
)
from src.application.use_cases.analyze_project_sources import (
    AnalyzeProjectSourcesUseCase,
)
from src.application.use_cases.delete_epic import DeleteEpicUseCase
from src.application.use_cases.delete_user_story import DeleteUserStoryUseCase
from src.application.use_cases.get_pipeline_status import GetPipelineStatusUseCase
from src.application.use_cases.get_project_backlog import GetProjectBacklogUseCase
from src.application.use_cases.update_epic import UpdateEpicUseCase
from src.application.use_cases.update_user_story import UpdateUserStoryUseCase
from src.application.use_cases.validate_pipeline_stage import (
    ValidatePipelineStageUseCase,
)
from src.domain.exceptions import (
    BusinessRuleViolationException,
    EntityNotFoundException,
    ExternalServiceException,
)
from src.domain.models.epic import Epic
from src.domain.models.user_story import UserStory
from src.domain.models.user import User
from src.presentation.dependencies import (
    get_analyze_project_sources_use_case,
    get_current_user,
    get_delete_epic_use_case,
    get_delete_user_story_use_case,
    get_get_pipeline_status_use_case,
    get_get_project_backlog_use_case,
    get_update_epic_use_case,
    get_update_user_story_use_case,
    get_validate_pipeline_stage_use_case,
)

router = APIRouter(prefix="/projects", tags=["Backlog"])


def _to_story_response(story: UserStory) -> UserStoryResponseDTO:
    return UserStoryResponseDTO(
        id=str(story.id),
        epic_id=str(story.epic_id),
        role=story.role,
        need=story.need,
        benefit=story.benefit,
        story_type=story.story_type,
        status=story.status,
        assignee_id=str(story.assignee_id) if story.assignee_id else None,
    )


def _to_epic_response(epic: Epic, stories: list[UserStory]) -> EpicResponseDTO:
    return EpicResponseDTO(
        id=str(epic.id),
        project_id=str(epic.project_id),
        title=epic.title,
        description=epic.description,
        stories=[_to_story_response(story) for story in stories],
    )


@router.post("/{project_id}/analyze", response_model=BacklogResponseDTO)
async def analyze_project_sources(
    project_id: UUID,
    payload: AnalyzeProjectRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: AnalyzeProjectSourcesUseCase = Depends(get_analyze_project_sources_use_case),
):
    try:
        source_ids = [UUID(source_id) for source_id in payload.source_ids]
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="source_ids debe contener UUIDs válidos",
        ) from exc

    try:
        rows = await use_case.execute(project_id, current_user.id, source_ids)
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except BusinessRuleViolationException as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc
    except ExternalServiceException as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)
        ) from exc

    return BacklogResponseDTO(
        epics=[_to_epic_response(epic, stories) for epic, stories in rows]
    )


@router.get("/{project_id}/backlog", response_model=BacklogResponseDTO)
async def get_project_backlog(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: GetProjectBacklogUseCase = Depends(get_get_project_backlog_use_case),
):
    try:
        rows = await use_case.execute(project_id)
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return BacklogResponseDTO(
        epics=[_to_epic_response(epic, stories) for epic, stories in rows]
    )


@router.patch("/{project_id}/epics/{epic_id}", response_model=EpicResponseDTO)
async def update_epic(
    project_id: UUID,
    epic_id: UUID,
    payload: UpdateEpicRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: UpdateEpicUseCase = Depends(get_update_epic_use_case),
):
    try:
        epic = await use_case.execute(epic_id, payload.title, payload.description)
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return _to_epic_response(epic, [])


@router.delete("/{project_id}/epics/{epic_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_epic(
    project_id: UUID,
    epic_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: DeleteEpicUseCase = Depends(get_delete_epic_use_case),
):
    try:
        await use_case.execute(epic_id)
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc


@router.patch("/{project_id}/stories/{story_id}", response_model=UserStoryResponseDTO)
async def update_user_story(
    project_id: UUID,
    story_id: UUID,
    payload: UpdateUserStoryRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: UpdateUserStoryUseCase = Depends(get_update_user_story_use_case),
):
    try:
        story = await use_case.execute(
            story_id, payload.role, payload.need, payload.benefit
        )
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return _to_story_response(story)


@router.delete("/{project_id}/stories/{story_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_story(
    project_id: UUID,
    story_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: DeleteUserStoryUseCase = Depends(get_delete_user_story_use_case),
):
    try:
        await use_case.execute(story_id)
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc


@router.get("/{project_id}/pipeline", response_model=PipelineStatusResponseDTO)
async def get_pipeline_status(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: GetPipelineStatusUseCase = Depends(get_get_pipeline_status_use_case),
):
    try:
        run, stage = await use_case.execute(project_id)
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return PipelineStatusResponseDTO(
        run_status=run.status,
        current_stage=run.current_stage,
        stages=[PipelineStageResponseDTO(stage_number=stage.stage_number, status=stage.status)],
    )


@router.post("/{project_id}/pipeline/stage1/validate", response_model=PipelineStageResponseDTO)
async def validate_stage1(
    project_id: UUID,
    payload: ValidateStageRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: ValidatePipelineStageUseCase = Depends(get_validate_pipeline_stage_use_case),
):
    try:
        stage = await use_case.execute(
            project_id, current_user.id, payload.decision, payload.changes
        )
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return PipelineStageResponseDTO(stage_number=stage.stage_number, status=stage.status)
