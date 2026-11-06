from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status

from src.application.dtos.corpus import (
    BuildCorpusRequestDTO,
    CorpusResponseDTO,
    CorpusSectionResponseDTO,
)
from src.application.dtos.project import (
    CreateProjectRequestDTO,
    ProjectListItemResponseDTO,
    ProjectListResponseDTO,
    ProjectResponseDTO,
    ProjectTemplateResponseDTO,
)
from src.application.dtos.source import SourceResponseDTO, SourceType
from src.application.use_cases.build_project_corpus import (
    BuildProjectCorpusUseCase,
    CorpusResult,
)
from src.application.use_cases.create_project import CreateProjectUseCase
from src.application.use_cases.list_my_projects import ListMyProjectsUseCase
from src.application.use_cases.list_project_sources import ListProjectSourcesUseCase
from src.application.use_cases.upload_source import UploadSourceUseCase
from src.domain.exceptions import EntityNotFoundException, ExternalServiceException
from src.domain.models.project import Project, ProjectListEntry
from src.domain.models.source import Source
from src.domain.models.user import User
from src.domain.services.prioritization_rubric import PRIORITIZATION_METHODS
from src.domain.services.project_templates import PROJECT_TEMPLATES
from src.infrastructure.config import settings
from src.presentation.dependencies import (
    get_build_project_corpus_use_case,
    get_create_project_use_case,
    get_current_user,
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


def _to_project_list_item(entry: ProjectListEntry) -> ProjectListItemResponseDTO:
    project = entry.project
    return ProjectListItemResponseDTO(
        id=str(project.id),
        name=project.name,
        description=project.description,
        project_type=project.project_type,
        created_at=project.created_at,
        member_count=entry.member_count,
        source_count=entry.source_count,
        my_role=entry.my_role,
        current_stage=entry.current_stage,
        stage_status=entry.stage_status,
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
        items=[_to_project_list_item(row) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/templates", response_model=list[ProjectTemplateResponseDTO])
async def list_project_templates(current_user: User = Depends(get_current_user)):
    method_labels = {m.key: m.label for m in PRIORITIZATION_METHODS}
    return [
        ProjectTemplateResponseDTO(
            key=t.key,
            name=t.name,
            summary=t.summary,
            project_type=t.project_type,
            prioritization_method=t.prioritization_method,
            prioritization_method_label=method_labels[t.prioritization_method],
            description=t.description,
            suggested_sources=list(t.suggested_sources),
        )
        for t in PROJECT_TEMPLATES
    ]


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
            template_key=payload.template_key,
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


def _to_corpus_response(result: CorpusResult) -> CorpusResponseDTO:
    return CorpusResponseDTO(
        combined_text=result.combined_text,
        total_chars=result.total_chars,
        sections=[
            CorpusSectionResponseDTO(
                source_id=str(section.source_id),
                file_name=section.file_name,
                type=section.type,
                included=section.included,
                reason=section.reason,
                char_count=section.char_count,
            )
            for section in result.sections
        ],
    )


@router.post("/{project_id}/corpus", response_model=CorpusResponseDTO)
async def build_project_corpus(
    project_id: UUID,
    payload: BuildCorpusRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: BuildProjectCorpusUseCase = Depends(get_build_project_corpus_use_case),
):
    try:
        source_ids = [UUID(source_id) for source_id in payload.source_ids]
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="source_ids debe contener UUIDs válidos",
        ) from exc

    try:
        result = await use_case.execute(project_id, source_ids)
    except EntityNotFoundException as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except ExternalServiceException as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)
        ) from exc

    return _to_corpus_response(result)
