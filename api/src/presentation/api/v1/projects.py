from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status

from src.application.dtos.agent_config import (
    AgentConfigResponseDTO,
    CreateAgentConfigRequestDTO,
)
from src.application.dtos.project import (
    CreateProjectRequestDTO,
    ProjectListItemResponseDTO,
    ProjectListResponseDTO,
    ProjectResponseDTO,
)
from src.application.dtos.source import SourceResponseDTO, SourceType
from src.application.use_cases.create_agent_config import CreateAgentConfigUseCase
from src.application.use_cases.create_project import CreateProjectUseCase
from src.application.use_cases.list_agent_configs import ListAgentConfigsUseCase
from src.application.use_cases.list_my_projects import ListMyProjectsUseCase
from src.application.use_cases.list_project_sources import ListProjectSourcesUseCase
from src.application.use_cases.upload_source import UploadSourceUseCase
from src.domain.exceptions import EntityNotFoundException
from src.domain.models.agent_config import AgentConfig
from src.domain.models.project import Project
from src.domain.models.source import Source
from src.domain.models.user import User
from src.infrastructure.config import settings
from src.presentation.dependencies import (
    get_create_agent_config_use_case,
    get_create_project_use_case,
    get_current_user,
    get_list_agent_configs_use_case,
    get_list_my_projects_use_case,
    get_list_project_sources_use_case,
    get_upload_source_use_case,
)

router = APIRouter(prefix="/projects", tags=["Projects"])

MAX_UPLOAD_BYTES = settings.max_upload_size_mb * 1024 * 1024


def _to_project_response(project: Project) -> ProjectResponseDTO:
    return ProjectResponseDTO(
        id=str(project.id),
        name=project.name,
        description=project.description,
        project_type=project.project_type,
        created_at=project.created_at,
    )


def _to_project_list_item(
    project: Project, member_count: int, source_count: int, my_role: str
) -> ProjectListItemResponseDTO:
    return ProjectListItemResponseDTO(
        id=str(project.id),
        name=project.name,
        description=project.description,
        project_type=project.project_type,
        created_at=project.created_at,
        member_count=member_count,
        source_count=source_count,
        my_role=my_role,
    )


def _to_source_response(source: Source) -> SourceResponseDTO:
    return SourceResponseDTO(
        id=str(source.id),
        project_id=str(source.project_id),
        type=source.type,
        file_name=source.file_name,
        status=source.status,
        created_at=source.created_at,
    )


def _to_agent_config_response(config: AgentConfig) -> AgentConfigResponseDTO:
    return AgentConfigResponseDTO(
        id=str(config.id),
        project_id=str(config.project_id),
        provider=config.provider,
        model_name=config.model_name,
        base_url=config.base_url,
        has_api_key=bool(config.api_key_encrypted),
        is_active=config.is_active,
        created_at=config.created_at,
    )


@router.get("", response_model=ProjectListResponseDTO)
async def list_my_projects(
    search: str | None = Query(default=None, max_length=200),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    use_case: ListMyProjectsUseCase = Depends(get_list_my_projects_use_case),
):
    rows, total = await use_case.execute(
        current_user.id, search=search, page=page, page_size=page_size
    )
    return ProjectListResponseDTO(
        items=[_to_project_list_item(*row) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=ProjectResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: CreateProjectRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: CreateProjectUseCase = Depends(get_create_project_use_case),
):
    try:
        project = await use_case.execute(
            created_by_user_id=current_user.id,
            name=payload.name,
            description=payload.description,
            project_type=payload.project_type,
            team_id=UUID(payload.team_id) if payload.team_id else None,
        )
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return _to_project_response(project)


@router.post(
    "/{project_id}/sources",
    response_model=SourceResponseDTO,
    status_code=status.HTTP_201_CREATED,
)
async def upload_source(
    project_id: UUID,
    type: SourceType = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    use_case: UploadSourceUseCase = Depends(get_upload_source_use_case),
):
    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"El archivo supera el máximo permitido de {settings.max_upload_size_mb}MB",
        )
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="El archivo está vacío"
        )

    try:
        source = await use_case.execute(
            project_id=project_id,
            uploaded_by_user_id=current_user.id,
            source_type=type,
            file_name=file.filename or "archivo",
            content=content,
        )
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return _to_source_response(source)


@router.get("/{project_id}/sources", response_model=list[SourceResponseDTO])
async def list_sources(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: ListProjectSourcesUseCase = Depends(get_list_project_sources_use_case),
):
    try:
        sources = await use_case.execute(project_id)
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return [_to_source_response(source) for source in sources]


@router.post(
    "/{project_id}/agent-configs",
    response_model=AgentConfigResponseDTO,
    status_code=status.HTTP_201_CREATED,
)
async def create_agent_config(
    project_id: UUID,
    payload: CreateAgentConfigRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: CreateAgentConfigUseCase = Depends(get_create_agent_config_use_case),
):
    try:
        config = await use_case.execute(
            project_id=project_id,
            provider=payload.provider,
            model_name=payload.model_name,
            base_url=payload.base_url,
            api_key=payload.api_key,
        )
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return _to_agent_config_response(config)


@router.get("/{project_id}/agent-configs", response_model=list[AgentConfigResponseDTO])
async def list_agent_configs(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: ListAgentConfigsUseCase = Depends(get_list_agent_configs_use_case),
):
    try:
        configs = await use_case.execute(project_id)
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc

    return [_to_agent_config_response(config) for config in configs]
