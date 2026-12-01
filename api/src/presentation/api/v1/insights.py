"""Endpoints construidos sobre el backlog final: spec técnica, reporte del
proyecto y dashboard global."""

import re
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from src.application.dtos.insights import (
    ApiEndpointSpecDTO,
    DashboardProjectDTO,
    DashboardResponseDTO,
    EpicSpecDTO,
    ProjectReportResponseDTO,
    SprintDTO,
    StageCountDTO,
    StageRejectionsDTO,
    StoryRefDTO,
    StorySpecDTO,
    TechnicalSpecResponseDTO,
    ValidationKpisDTO,
    WorkAnalysisDTO,
    WorkRisksDTO,
)
from src.application.use_cases.generate_technical_spec import GenerateTechnicalSpecUseCase
from src.application.use_cases.get_dashboard import GetDashboardUseCase
from src.application.use_cases.get_project_report import GetProjectReportUseCase
from src.application.use_cases.get_scrum_metrics import GetScrumMetricsUseCase
from src.application.use_cases.scrum_support import utc_today
from src.application.use_cases.get_smart_backlog import SmartBacklog
from src.application.use_cases.get_technical_spec import GetTechnicalSpecUseCase
from src.domain.models.hitl_validation import APPROVED, REJECTED
from src.domain.models.technical_spec import StorySpec, TechnicalSpec
from src.domain.models.user import User
from src.domain.services.backlog_consolidator import BacklogItem
from src.domain.services.work_analysis import DEFAULT_SPRINT_WEEKS, DEFAULT_VELOCITY
from src.presentation.api.v1.errors import HANDLED_EXCEPTIONS, to_http_exception
from src.presentation.api.v1.csv_export import attachment
from src.presentation.api.v1.history import to_history_item
from src.presentation.api.v1.portfolio_metrics_export import (
    portfolio_metrics_to_csv,
    portfolio_metrics_to_pdf,
)
from src.presentation.api.v1.smart_backlog import to_smart_backlog_response, to_story_dto
from src.presentation.api.v1.spec_markdown import render_spec_markdown
from src.presentation.dependencies import (
    get_current_user,
    get_generate_technical_spec_use_case,
    get_get_dashboard_use_case,
    get_get_project_report_use_case,
    get_get_technical_spec_use_case,
)
from src.presentation.scrum_dependencies import get_scrum_metrics_use_case

router = APIRouter(tags=["Insights"])


# ---- Spec técnica ----


def _to_story_spec(item: BacklogItem, spec: StorySpec | None) -> StorySpecDTO:
    return StorySpecDTO(
        story=to_story_dto(item),
        technical_notes=spec.technical_notes if spec else None,
        tasks=spec.tasks if spec else [],
        tests=spec.tests if spec else [],
    )


def _to_spec_response(
    backlog: SmartBacklog, specs: dict[UUID, TechnicalSpec]
) -> TechnicalSpecResponseDTO:
    epics = []
    for group in backlog.epics:
        spec = specs.get(group.epic.id)
        story_specs = {s.story_id: s for s in spec.stories} if spec else {}
        epics.append(
            EpicSpecDTO(
                epic_id=str(group.epic.id),
                epic_title=group.epic.title,
                epic_description=group.epic.description,
                story_points=group.story_points,
                generated=spec is not None,
                generated_at=spec.generated_at if spec else None,
                overview=spec.overview if spec else None,
                components=spec.components if spec else [],
                data_model=spec.data_model if spec else [],
                api_endpoints=[
                    ApiEndpointSpecDTO(method=e.method, path=e.path, description=e.description)
                    for e in (spec.api_endpoints if spec else [])
                ],
                risks=spec.risks if spec else [],
                stories=[
                    _to_story_spec(item, story_specs.get(item.story.id)) for item in group.items
                ],
            )
        )
    return TechnicalSpecResponseDTO(
        project_id=str(backlog.project.id),
        project_name=backlog.project.name,
        project_description=backlog.project.description,
        epics=epics,
    )


async def _spec(project_id: UUID, use_case: GetTechnicalSpecUseCase) -> TechnicalSpecResponseDTO:
    backlog, specs = await use_case.execute(project_id)
    return _to_spec_response(backlog, specs)


@router.get("/projects/{project_id}/spec", response_model=TechnicalSpecResponseDTO)
async def get_technical_spec(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: GetTechnicalSpecUseCase = Depends(get_get_technical_spec_use_case),
):
    try:
        return await _spec(project_id, use_case)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc


@router.post("/projects/{project_id}/spec", response_model=TechnicalSpecResponseDTO)
async def generate_technical_spec(
    project_id: UUID,
    epic_id: UUID | None = None,
    current_user: User = Depends(get_current_user),
    use_case: GenerateTechnicalSpecUseCase = Depends(get_generate_technical_spec_use_case),
    spec_use_case: GetTechnicalSpecUseCase = Depends(get_get_technical_spec_use_case),
):
    """Genera con IA la spec de todas las épicas, o solo de `epic_id`."""
    try:
        await use_case.execute(project_id, current_user.id, epic_id)
        return await _spec(project_id, spec_use_case)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc


@router.get("/projects/{project_id}/spec/export")
async def export_technical_spec(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: GetTechnicalSpecUseCase = Depends(get_get_technical_spec_use_case),
):
    try:
        spec = await _spec(project_id, use_case)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    slug = re.sub(r"[^a-z0-9]+", "-", spec.project_name.lower()).strip("-") or "proyecto"
    return Response(
        content=render_spec_markdown(spec),
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="spec-{slug}.md"'},
    )


# ---- Reporte del proyecto ----


def _to_story_ref(item: BacklogItem) -> StoryRefDTO:
    return StoryRefDTO(
        id=str(item.story.id),
        priority=item.priority,
        epic_title=item.epic.title,
        role=item.story.role,
        need=item.story.need,
        benefit=item.story.benefit,
        story_type=item.story.story_type,
        story_points=item.estimation.story_points if item.estimation else None,
        moscow=item.prioritization.moscow if item.prioritization else None,
    )


def _refs(items: list[BacklogItem]) -> list[StoryRefDTO]:
    return [_to_story_ref(item) for item in items]


@router.get("/projects/{project_id}/report", response_model=ProjectReportResponseDTO)
async def get_project_report(
    project_id: UUID,
    velocity: int = Query(default=DEFAULT_VELOCITY, ge=1, le=500),
    sprint_weeks: int = Query(default=DEFAULT_SPRINT_WEEKS, ge=1, le=8),
    current_user: User = Depends(get_current_user),
    use_case: GetProjectReportUseCase = Depends(get_get_project_report_use_case),
):
    try:
        report = await use_case.execute(project_id, current_user.id, velocity, sprint_weeks)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc

    work = report.work
    decisions = [entry.validation.decision for entry in report.validations]
    return ProjectReportResponseDTO(
        backlog=to_smart_backlog_response(report.backlog),
        work=WorkAnalysisDTO(
            velocity=work.velocity,
            sprint_weeks=work.sprint_weeks,
            total_sprints=len(work.sprints),
            total_weeks=work.total_weeks,
            must_sprints=work.must_sprints,
            adjusted_percent=work.adjusted_percent,
            confidence_counts=work.confidence_counts,
            sprints=[
                SprintDTO(number=s.number, story_points=s.story_points, stories=_refs(s.items))
                for s in work.sprints
            ],
            risks=WorkRisksDTO(
                spikes=_refs(work.spikes),
                low_confidence=_refs(work.low_confidence),
                oversized=_refs(work.oversized),
                without_criteria=_refs(work.without_criteria),
            ),
        ),
        validations=ValidationKpisDTO(
            total=len(decisions),
            approved=decisions.count(APPROVED),
            rejected=decisions.count(REJECTED),
            rejections_by_stage=[
                StageRejectionsDTO(stage_number=stage, rejections=count)
                for stage, count in sorted(report.rejections_by_stage.items())
            ],
        ),
    )


# ---- Dashboard global ----


@router.get("/dashboard", response_model=DashboardResponseDTO)
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    use_case: GetDashboardUseCase = Depends(get_get_dashboard_use_case),
):
    dashboard = await use_case.execute(current_user.id)
    projects = dashboard.projects
    return DashboardResponseDTO(
        total_projects=len(projects),
        completed_projects=sum(1 for p in projects if p.completed),
        total_stories=sum(p.totals.stories for p in projects),
        total_story_points=sum(p.totals.story_points for p in projects),
        ia_stories=sum(p.totals.ia_stories for p in projects),
        approved_validations=dashboard.approved_validations,
        rejected_validations=dashboard.rejected_validations,
        projects_by_stage=[
            StageCountDTO(stage_number=stage, count=count)
            for stage, count in sorted(dashboard.projects_by_stage.items())
        ],
        projects=[
            DashboardProjectDTO(
                id=str(p.entry.project.id),
                name=p.entry.project.name,
                current_stage=p.entry.current_stage,
                stage_status=p.entry.stage_status,
                stories=p.totals.stories,
                story_points=p.totals.story_points,
            )
            for p in projects
        ],
        recent_validations=[to_history_item(row) for row in dashboard.recent_validations],
    )


@router.get("/dashboard/scrum-metrics/export")
async def export_dashboard_scrum_metrics(
    project_ids: list[UUID] = Query(min_length=1, max_length=100),
    format: Literal["csv", "pdf"] = "csv",
    current_user: User = Depends(get_current_user),
    dashboard_use_case: GetDashboardUseCase = Depends(get_get_dashboard_use_case),
    metrics_use_case: GetScrumMetricsUseCase = Depends(get_scrum_metrics_use_case),
):
    """Descarga todos los sprints de los proyectos seleccionados en el dashboard."""
    dashboard = await dashboard_use_case.execute(current_user.id)
    allowed_ids = {item.entry.project.id for item in dashboard.projects}
    selected_ids = list(dict.fromkeys(project_ids))
    if any(project_id not in allowed_ids for project_id in selected_ids):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes acceso a uno o más proyectos seleccionados.",
        )

    try:
        reports = [await metrics_use_case.execute(project_id) for project_id in selected_ids]
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc

    today = utc_today()
    filename = f"metricas-sprints-{today.isoformat()}.{format}"
    if format == "pdf":
        return Response(
            content=portfolio_metrics_to_pdf(reports, today),
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    return attachment(
        portfolio_metrics_to_csv(reports, today), "text/csv; charset=utf-8", filename
    )
