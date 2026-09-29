from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from src.application.dtos.project import CreateProjectRequestDTO, ProjectResponseDTO
from src.application.dtos.source import SourceResponseDTO, SourceType
from src.application.use_cases.create_project import CreateProjectUseCase
from src.application.use_cases.list_project_sources import ListProjectSourcesUseCase
from src.application.use_cases.upload_source import UploadSourceUseCase
from src.domain.exceptions import EntityNotFoundException
from src.domain.models.project import Project
from src.domain.models.source import Source
from src.domain.models.user import User
from src.infrastructure.config import settings
from src.presentation.dependencies import (
    get_create_project_use_case,
    get_current_user,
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


def _to_source_response(source: Source) -> SourceResponseDTO:
    return SourceResponseDTO(
        id=str(source.id),
        project_id=str(source.project_id),
        type=source.type,
        file_name=source.file_name,
        status=source.status,
        created_at=source.created_at,
    )


@router.post("", response_model=ProjectResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: CreateProjectRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: CreateProjectUseCase = Depends(get_create_project_use_case),
):
    project = await use_case.execute(
        created_by_user_id=current_user.id,
        name=payload.name,
        description=payload.description,
        project_type=payload.project_type,
    )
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
