"""Ejecución Scrum del proyecto: sprints, tablero, ceremonias, defectos y métricas."""

from datetime import date, datetime
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from src.application.dtos.scrum import (
    ActiveSprintDTO,
    AgingItemDTO,
    AvailableStoryDTO,
    BlockerDTO,
    CeremonyNotesRequestDTO,
    CreateSprintRequestDTO,
    DailyDTO,
    DailyEntryDTO,
    DailyEntryRequestDTO,
    DayPointDTO,
    DefectDTO,
    DefectRequestDTO,
    DefectUpdateRequestDTO,
    FlowDTO,
    HealthCheckRequestDTO,
    HealthDimensionDTO,
    MemberDTO,
    MemberMetricsDTO,
    QualityDTO,
    RetroDTO,
    RetroItemDTO,
    RetroItemRequestDTO,
    RetroItemUpdateRequestDTO,
    ScrumMetricsDTO,
    ScrumOverviewDTO,
    ScrumStoryDTO,
    SprintBoardDTO,
    SprintDTO,
    SprintItemDTO,
    SprintSummaryDTO,
    TeamHealthDTO,
    UpdateSprintItemRequestDTO,
    VelocityDTO,
)
from src.application.use_cases.get_scrum_metrics import (
    GetScrumMetricsUseCase,
    ScrumMetricsReport,
)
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
from src.application.use_cases.scrum_support import utc_today
from src.domain.exceptions import BusinessRuleViolationException
from src.domain.models.ceremony import HEALTH_DIMENSIONS
from src.domain.models.defect import Defect
from src.domain.models.sprint import Sprint
from src.domain.models.user import User
from src.domain.services.backlog_consolidator import BacklogItem
from src.domain.services.scrum_metrics import SprintSummary
from src.presentation.api.v1.csv_export import attachment, slugify
from src.presentation.api.v1.errors import HANDLED_EXCEPTIONS, to_http_exception
from src.presentation.api.v1.scrum_metrics_csv import metrics_to_csv
from src.presentation.scrum_dependencies import (
    get_add_retro_item_use_case,
    get_close_sprint_use_case,
    get_create_defect_use_case,
    get_create_sprint_use_case,
    get_daily_use_case,
    get_delete_retro_item_use_case,
    get_delete_sprint_use_case,
    get_list_defects_use_case,
    get_retro_use_case,
    get_save_ceremony_notes_use_case,
    get_save_daily_entry_use_case,
    get_save_health_check_use_case,
    get_scrum_metrics_use_case,
    get_scrum_overview_use_case,
    get_sprint_board_use_case,
    get_start_sprint_use_case,
    get_update_defect_use_case,
    get_update_retro_item_use_case,
    get_update_sprint_item_use_case,
    require_project_member,
)

router = APIRouter(prefix="/projects/{project_id}/scrum", tags=["Scrum"])
Member = Depends(require_project_member)


# ---- Mapeo a DTOs ----


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def _parse_uuid(value: str | None) -> UUID | None:
    if not value:
        return None
    try:
        return UUID(value)
    except ValueError as exc:
        raise to_http_exception(BusinessRuleViolationException("Identificador no válido")) from exc


def _members(names: dict[UUID, str]) -> list[MemberDTO]:
    return [MemberDTO(user_id=str(user_id), name=name) for user_id, name in names.items()]


def _story(item: BacklogItem | None, names: dict[UUID, str]) -> ScrumStoryDTO | None:
    if not item:
        return None
    assignee = item.story.assignee_id
    return ScrumStoryDTO(
        id=str(item.story.id),
        priority=item.priority,
        epic_title=item.epic.title,
        role=item.story.role,
        need=item.story.need,
        story_type=item.story.story_type,
        story_points=item.story_points,
        assignee_id=str(assignee) if assignee else None,
        assignee_name=names.get(assignee) if assignee else None,
    )


def _sprint(sprint: Sprint) -> SprintDTO:
    return SprintDTO(
        id=str(sprint.id),
        number=sprint.number,
        goal=sprint.goal,
        status=sprint.status,
        start_date=sprint.start_date,
        end_date=sprint.end_date,
        committed_points=sprint.committed_points,
    )


def _summary(summary: SprintSummary) -> SprintSummaryDTO:
    return SprintSummaryDTO(
        id=str(summary.sprint_id),
        **{k: v for k, v in vars(summary).items() if k != "sprint_id"},
    )


def _defect(defect: Defect) -> DefectDTO:
    return DefectDTO(
        id=str(defect.id),
        story_id=str(defect.story_id) if defect.story_id else None,
        title=defect.title,
        severity=defect.severity,
        escaped=defect.escaped,
        created_at=_iso(defect.created_at),
        resolved_at=_iso(defect.resolved_at),
    )


# ---- Sprints ----


@router.get("", response_model=ScrumOverviewDTO)
async def get_overview(
    project_id: UUID,
    _: User = Member,
    use_case: GetScrumOverviewUseCase = Depends(get_scrum_overview_use_case),
):
    try:
        overview = await use_case.execute(project_id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return ScrumOverviewDTO(
        sprints=[_summary(s) for s in overview.sprints],
        available=[
            AvailableStoryDTO(story=_story(a.item, {}), carried_over=a.carried_over)
            for a in overview.available
        ],
        suggested_capacity=overview.suggested_capacity,
    )


@router.post("/sprints", response_model=SprintDTO, status_code=status.HTTP_201_CREATED)
async def create_sprint(
    project_id: UUID,
    body: CreateSprintRequestDTO,
    user: User = Member,
    use_case: CreateSprintUseCase = Depends(get_create_sprint_use_case),
):
    story_ids = [_parse_uuid(story_id) for story_id in body.story_ids]
    try:
        sprint = await use_case.execute(
            project_id, user.id, body.goal, body.start_date, body.end_date, story_ids, body.notes
        )
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return _sprint(sprint)


@router.get("/sprints/{sprint_id}", response_model=SprintBoardDTO)
async def get_sprint_board(
    project_id: UUID,
    sprint_id: UUID,
    _: User = Member,
    use_case: GetSprintBoardUseCase = Depends(get_sprint_board_use_case),
):
    try:
        board = await use_case.execute(project_id, sprint_id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return SprintBoardDTO(
        sprint=_sprint(board.sprint),
        items=[
            SprintItemDTO(
                id=str(entry.item.id),
                story=_story(entry.story, board.member_names),
                story_points=entry.item.story_points,
                board_status=entry.item.board_status,
                review_result=entry.item.review_result,
                carried_over=entry.item.carried_over,
                started_at=_iso(entry.item.started_at),
                done_at=_iso(entry.item.done_at),
            )
            for entry in board.entries
        ],
        members=_members(board.member_names),
        notes=board.notes,
    )


@router.delete("/sprints/{sprint_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sprint(
    project_id: UUID,
    sprint_id: UUID,
    _: User = Member,
    use_case: DeleteSprintUseCase = Depends(get_delete_sprint_use_case),
):
    try:
        await use_case.execute(project_id, sprint_id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/sprints/{sprint_id}/start", response_model=SprintDTO)
async def start_sprint(
    project_id: UUID,
    sprint_id: UUID,
    _: User = Member,
    use_case: StartSprintUseCase = Depends(get_start_sprint_use_case),
):
    try:
        return _sprint(await use_case.execute(project_id, sprint_id))
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc


@router.post("/sprints/{sprint_id}/close", response_model=SprintDTO)
async def close_sprint(
    project_id: UUID,
    sprint_id: UUID,
    _: User = Member,
    use_case: CloseSprintUseCase = Depends(get_close_sprint_use_case),
):
    try:
        return _sprint(await use_case.execute(project_id, sprint_id))
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc


@router.patch("/sprints/{sprint_id}/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_sprint_item(
    project_id: UUID,
    sprint_id: UUID,
    item_id: UUID,
    body: UpdateSprintItemRequestDTO,
    user: User = Member,
    use_case: UpdateSprintItemUseCase = Depends(get_update_sprint_item_use_case),
):
    try:
        await use_case.execute(
            project_id,
            sprint_id,
            item_id,
            user.id,
            board_status=body.board_status,
            review_result=body.review_result,
            clear_review=body.clear_review,
        )
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/sprints/{sprint_id}/notes", status_code=status.HTTP_204_NO_CONTENT)
async def save_ceremony_notes(
    project_id: UUID,
    sprint_id: UUID,
    body: CeremonyNotesRequestDTO,
    user: User = Member,
    use_case: SaveCeremonyNotesUseCase = Depends(get_save_ceremony_notes_use_case),
):
    try:
        await use_case.execute(project_id, sprint_id, user.id, body.type, body.notes)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---- Daily ----


@router.get("/sprints/{sprint_id}/daily", response_model=DailyDTO)
async def get_daily(
    project_id: UUID,
    sprint_id: UUID,
    day: date | None = Query(default=None, alias="date"),
    _: User = Member,
    use_case: GetDailyUseCase = Depends(get_daily_use_case),
):
    try:
        daily = await use_case.execute(project_id, sprint_id, day or utc_today())
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    reported = {entry.user_id for entry in daily.entries}
    return DailyDTO(
        date=daily.day,
        entries=[
            DailyEntryDTO(
                user_id=str(entry.user_id),
                user_name=daily.member_names.get(entry.user_id, "Ex integrante"),
                yesterday=entry.yesterday,
                today=entry.today,
                blockers=entry.blockers,
                mood=entry.mood,
            )
            for entry in daily.entries
        ],
        missing=_members(
            {uid: name for uid, name in daily.member_names.items() if uid not in reported}
        ),
    )


@router.put("/sprints/{sprint_id}/daily", status_code=status.HTTP_204_NO_CONTENT)
async def save_daily_entry(
    project_id: UUID,
    sprint_id: UUID,
    body: DailyEntryRequestDTO,
    user: User = Member,
    use_case: SaveDailyEntryUseCase = Depends(get_save_daily_entry_use_case),
):
    try:
        await use_case.execute(
            project_id,
            sprint_id,
            user.id,
            body.date,
            body.yesterday,
            body.today,
            body.blockers,
            body.mood,
        )
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---- Retro ----


@router.get("/sprints/{sprint_id}/retro", response_model=RetroDTO)
async def get_retro(
    project_id: UUID,
    sprint_id: UUID,
    user: User = Member,
    use_case: GetRetroUseCase = Depends(get_retro_use_case),
):
    try:
        retro = await use_case.execute(project_id, sprint_id, user.id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return RetroDTO(
        notes=retro.notes,
        items=[
            RetroItemDTO(
                id=str(item.id),
                category=item.category,
                text=item.text,
                owner_id=str(item.owner_id) if item.owner_id else None,
                owner_name=retro.member_names.get(item.owner_id) if item.owner_id else None,
                done=item.done,
            )
            for item in retro.items
        ],
        dimensions=list(HEALTH_DIMENSIONS),
        my_scores=retro.my_scores,
        team_scores=retro.team_scores,
        respondents=retro.respondents,
        members=_members(retro.member_names),
    )


@router.post("/sprints/{sprint_id}/retro/items", status_code=status.HTTP_204_NO_CONTENT)
async def add_retro_item(
    project_id: UUID,
    sprint_id: UUID,
    body: RetroItemRequestDTO,
    user: User = Member,
    use_case: AddRetroItemUseCase = Depends(get_add_retro_item_use_case),
):
    try:
        await use_case.execute(
            project_id, sprint_id, user.id, body.category, body.text, _parse_uuid(body.owner_id)
        )
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch(
    "/sprints/{sprint_id}/retro/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def update_retro_item(
    project_id: UUID,
    sprint_id: UUID,
    item_id: UUID,
    body: RetroItemUpdateRequestDTO,
    _: User = Member,
    use_case: UpdateRetroItemUseCase = Depends(get_update_retro_item_use_case),
):
    try:
        await use_case.execute(project_id, sprint_id, item_id, body.done)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete(
    "/sprints/{sprint_id}/retro/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def delete_retro_item(
    project_id: UUID,
    sprint_id: UUID,
    item_id: UUID,
    _: User = Member,
    use_case: DeleteRetroItemUseCase = Depends(get_delete_retro_item_use_case),
):
    try:
        await use_case.execute(project_id, sprint_id, item_id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/sprints/{sprint_id}/retro/health", status_code=status.HTTP_204_NO_CONTENT)
async def save_health_check(
    project_id: UUID,
    sprint_id: UUID,
    body: HealthCheckRequestDTO,
    user: User = Member,
    use_case: SaveHealthCheckUseCase = Depends(get_save_health_check_use_case),
):
    try:
        await use_case.execute(project_id, sprint_id, user.id, body.scores)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---- Defectos ----


@router.get("/sprints/{sprint_id}/defects", response_model=list[DefectDTO])
async def list_defects(
    project_id: UUID,
    sprint_id: UUID,
    _: User = Member,
    use_case: ListDefectsUseCase = Depends(get_list_defects_use_case),
):
    try:
        return [_defect(defect) for defect in await use_case.execute(project_id, sprint_id)]
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc


@router.post(
    "/sprints/{sprint_id}/defects", response_model=DefectDTO, status_code=status.HTTP_201_CREATED
)
async def create_defect(
    project_id: UUID,
    sprint_id: UUID,
    body: DefectRequestDTO,
    _: User = Member,
    use_case: CreateDefectUseCase = Depends(get_create_defect_use_case),
):
    try:
        defect = await use_case.execute(
            project_id,
            sprint_id,
            body.title,
            body.severity,
            body.escaped,
            _parse_uuid(body.story_id),
        )
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return _defect(defect)


@router.patch("/defects/{defect_id}", response_model=DefectDTO)
async def update_defect(
    project_id: UUID,
    defect_id: UUID,
    body: DefectUpdateRequestDTO,
    _: User = Member,
    use_case: UpdateDefectUseCase = Depends(get_update_defect_use_case),
):
    try:
        return _defect(await use_case.execute(project_id, defect_id, body.resolved, body.escaped))
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc


# ---- Métricas ----


@router.get("/metrics", response_model=ScrumMetricsDTO)
async def get_metrics(
    project_id: UUID,
    _: User = Member,
    use_case: GetScrumMetricsUseCase = Depends(get_scrum_metrics_use_case),
):
    try:
        report = await use_case.execute(project_id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return _metrics_dto(report)


@router.get("/metrics/export")
async def export_metrics(
    project_id: UUID,
    format: Literal["csv"] = "csv",
    _: User = Member,
    use_case: GetScrumMetricsUseCase = Depends(get_scrum_metrics_use_case),
):
    """Descarga las métricas del equipo (el PDF se genera desde la vista
    imprimible del frontend)."""
    try:
        report = await use_case.execute(project_id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    today = utc_today()
    filename = f"metricas-{slugify(report.project_name, 'proyecto')}-{today.isoformat()}.{format}"
    content = metrics_to_csv(_metrics_dto(report), today)
    return attachment(content, "text/csv; charset=utf-8", filename)


def _metrics_dto(report: ScrumMetricsReport) -> ScrumMetricsDTO:
    metrics, names = report.metrics, report.member_names
    current = next((s for s in metrics.sprints if s.sprint_id == metrics.current_sprint_id), None)
    active = metrics.active
    return ScrumMetricsDTO(
        project_name=report.project_name,
        current_sprint_number=current.number if current else None,
        sprints=[_summary(s) for s in metrics.sprints],
        active=ActiveSprintDTO(
            id=str(active.sprint_id),
            number=active.number,
            goal=active.goal,
            start_date=active.start_date,
            end_date=active.end_date,
            total_points=active.total_points,
            done_points=active.done_points,
            progress_percent=active.progress_percent,
            elapsed_percent=active.elapsed_percent,
            overdue=active.overdue,
            status_counts=active.status_counts,
            burndown=[DayPointDTO(day=p.day, value=p.value) for p in active.burndown],
            wip_trend=[DayPointDTO(day=p.day, value=p.value) for p in active.wip_trend],
            aging=[
                AgingItemDTO(
                    story=_story(report.stories.get(a.story_id), names),
                    board_status=a.board_status,
                    days=a.days,
                )
                for a in active.aging
            ],
            blockers=[
                BlockerDTO(
                    user_name=names.get(b.user_id, "Ex integrante"), day=b.day, text=b.text
                )
                for b in active.blockers
            ],
        )
        if active
        else None,
        flow=FlowDTO(**vars(metrics.flow)),
        velocity=VelocityDTO(**vars(metrics.velocity)),
        quality=QualityDTO(**vars(metrics.quality)),
        team=TeamHealthDTO(
            avg_mood=metrics.team.avg_mood,
            previous_mood=metrics.team.previous_mood,
            health=[HealthDimensionDTO(**vars(h)) for h in metrics.team.health],
        ),
        members=[
            MemberMetricsDTO(
                name=names.get(m.user_id, ""),
                **{**vars(m), "user_id": str(m.user_id)},
            )
            for m in metrics.members
        ],
    )
