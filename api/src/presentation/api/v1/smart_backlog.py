import csv
import io
import re
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Response

from src.application.dtos.smart_backlog import (
    SmartBacklogEpicDTO,
    SmartBacklogResponseDTO,
    SmartBacklogStoryDTO,
    SmartBacklogSummaryDTO,
)
from src.application.use_cases.get_final_backlog import GetFinalBacklogUseCase
from src.application.use_cases.get_smart_backlog import GetSmartBacklogUseCase, SmartBacklog
from src.domain.models.user import User
from src.domain.services.backlog_consolidator import BacklogItem
from src.presentation.api.v1.errors import HANDLED_EXCEPTIONS, to_http_exception
from src.presentation.dependencies import (
    get_current_user,
    get_get_final_backlog_use_case,
    get_get_smart_backlog_use_case,
)

router = APIRouter(prefix="/projects", tags=["Smart Backlog"])

CSV_COLUMNS = (
    "prioridad",
    "epica",
    "id",
    "rol",
    "necesidad",
    "beneficio",
    "criterios_aceptacion",
    "tipo",
    "story_points",
    "spike",
    "moscow",
    "puntaje",
)


def to_story_dto(item: BacklogItem) -> SmartBacklogStoryDTO:
    story, estimation, prioritization = item.story, item.estimation, item.prioritization
    return SmartBacklogStoryDTO(
        id=str(story.id),
        priority=item.priority,
        role=story.role,
        need=story.need,
        benefit=story.benefit,
        acceptance_criteria=story.acceptance_criteria,
        story_type=story.story_type,
        status=story.status,
        story_points=estimation.story_points if estimation else None,
        needs_spike=estimation.needs_spike if estimation else False,
        moscow=prioritization.moscow if prioritization else None,
        score=prioritization.score if prioritization else None,
    )


def to_smart_backlog_response(backlog: SmartBacklog) -> SmartBacklogResponseDTO:
    summary = backlog.summary
    return SmartBacklogResponseDTO(
        project_id=str(backlog.project.id),
        project_name=backlog.project.name,
        method=backlog.method,
        approved=backlog.approved,
        summary=SmartBacklogSummaryDTO(
            total_epics=summary.total_epics,
            total_stories=summary.total_stories,
            total_story_points=summary.total_story_points,
            spikes=summary.spikes,
            stories_by_type=summary.stories_by_type,
            story_points_by_type=summary.story_points_by_type,
            stories_by_moscow=summary.stories_by_moscow,
        ),
        epics=[
            SmartBacklogEpicDTO(
                id=str(group.epic.id),
                title=group.epic.title,
                description=group.epic.description,
                story_points=group.story_points,
                stories=[to_story_dto(item) for item in group.items],
            )
            for group in backlog.epics
        ],
    )


def _csv_cell(value: object) -> object:
    """Evita que Excel/Sheets interpreten como fórmula un texto que empieza
    por =, +, - o @ (CSV injection, OWASP)."""
    if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + value
    return value


def _to_csv(backlog: SmartBacklogResponseDTO) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(CSV_COLUMNS)
    for epic in backlog.epics:
        for story in epic.stories:
            row = [
                story.priority,
                epic.title,
                story.id,
                story.role,
                story.need,
                story.benefit,
                " | ".join(story.acceptance_criteria),
                story.story_type,
                story.story_points,
                "si" if story.needs_spike else "no",
                story.moscow,
                story.score,
            ]
            writer.writerow([_csv_cell(value) for value in row])
    # BOM para que Excel abra bien las tildes.
    return "\ufeff" + buffer.getvalue()


def _filename(project_name: str, extension: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", project_name.lower()).strip("-") or "backlog"
    return f"smart-backlog-{slug}.{extension}"


@router.get("/{project_id}/smart-backlog", response_model=SmartBacklogResponseDTO)
async def get_smart_backlog(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: GetSmartBacklogUseCase = Depends(get_get_smart_backlog_use_case),
):
    try:
        return to_smart_backlog_response(await use_case.execute(project_id))
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc


@router.get("/{project_id}/smart-backlog/export")
async def export_smart_backlog(
    project_id: UUID,
    format: Literal["csv", "json"] = "json",
    current_user: User = Depends(get_current_user),
    use_case: GetFinalBacklogUseCase = Depends(get_get_final_backlog_use_case),
):
    try:
        backlog = to_smart_backlog_response(await use_case.execute(project_id))
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc

    if format == "csv":
        content, media_type = _to_csv(backlog), "text/csv; charset=utf-8"
    else:
        content, media_type = backlog.model_dump_json(indent=2), "application/json"
    filename = _filename(backlog.project_name, format)
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
