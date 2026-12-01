"""Métricas de la ejecución Scrum de un proyecto: avance, retrasos,
velocidad, flujo (WIP, Cycle Time, Throughput), calidad y salud del equipo.
Funciones puras sobre los registros de sprints y ceremonias."""

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, timedelta
from statistics import mean, median
from uuid import UUID

from src.domain.models.ceremony import (
    DAILY,
    HEALTH_DIMENSIONS,
    RETRO,
    Ceremony,
    DailyEntry,
    HealthScore,
)
from src.domain.models.defect import Defect
from src.domain.models.sprint import (
    ACCEPTED,
    ACTIVE,
    BOARD_STATUSES,
    CLOSED,
    DONE,
    PLANNED,
    REJECTED,
    TODO,
    WIP_STATUSES,
    Sprint,
    SprintItem,
    SprintItemEvent,
)
from src.domain.services.work_analysis import DEFAULT_VELOCITY

# Una HU en curso por más días que esto se considera envejecida.
AGING_DAYS = 3
VELOCITY_WINDOW = 3


@dataclass
class ScrumData:
    sprints: list[Sprint]
    items: list[SprintItem]
    events: list[SprintItemEvent]
    ceremonies: list[Ceremony]
    daily_entries: list[DailyEntry]
    health_scores: list[HealthScore]
    defects: list[Defect]
    # story_id -> integrante responsable de la HU.
    assignees: dict[UUID, UUID | None]
    member_ids: list[UUID]
    today: date


@dataclass
class DayPoint:
    day: date
    value: float


@dataclass
class SprintSummary:
    sprint_id: UUID
    number: int
    goal: str | None
    status: str
    start_date: date
    end_date: date
    committed_points: int
    planned_points: int
    completed_points: int
    # Throughput: HU completadas en el sprint.
    completed_stories: int
    carry_over_stories: int
    carry_over_points: int
    accepted: int
    rejected: int
    defects: int
    escaped_defects: int
    avg_cycle_days: float | None
    avg_mood: float | None


@dataclass
class AgingItem:
    story_id: UUID
    board_status: str
    days: int


@dataclass
class Blocker:
    user_id: UUID
    day: date
    text: str


@dataclass
class ActiveSprintProgress:
    sprint_id: UUID
    number: int
    goal: str | None
    start_date: date
    end_date: date
    total_points: int
    done_points: int
    progress_percent: int
    elapsed_percent: int
    overdue: bool
    status_counts: dict[str, int]
    burndown: list[DayPoint]
    wip_trend: list[DayPoint]
    aging: list[AgingItem]
    blockers: list[Blocker]


@dataclass
class FlowMetrics:
    wip: int
    avg_cycle_days: float | None
    median_cycle_days: float | None
    avg_throughput: float | None


@dataclass
class VelocityMetrics:
    average: float | None
    # Porcentaje de lo comprometido que se completó (sprints cerrados).
    say_do_percent: int | None
    suggested_capacity: int


@dataclass
class QualityMetrics:
    acceptance_percent: int | None
    accepted: int
    rejected: int
    defects: int
    escaped_defects: int
    open_defects: int
    carry_over_percent: int | None


@dataclass
class HealthDimension:
    dimension: str
    current: float | None
    previous: float | None


@dataclass
class TeamHealth:
    avg_mood: float | None
    previous_mood: float | None
    health: list[HealthDimension]


@dataclass
class MemberMetrics:
    user_id: UUID
    assigned_stories: int
    assigned_points: int
    wip: int
    completed_stories: int
    completed_points: int
    avg_cycle_days: float | None
    blockers: int
    avg_mood: float | None
    dailies: int


@dataclass
class ScrumMetrics:
    # Sprint de referencia para las métricas "actuales": el activo o el último.
    current_sprint_id: UUID | None
    sprints: list[SprintSummary]
    active: ActiveSprintProgress | None
    flow: FlowMetrics
    velocity: VelocityMetrics
    quality: QualityMetrics
    team: TeamHealth
    members: list[MemberMetrics] = field(default_factory=list)


def _avg(values: Iterable[float]) -> float | None:
    values = list(values)
    return round(mean(values), 1) if values else None


def _percent(part: float, total: float) -> int | None:
    return round(part * 100 / total) if total else None


def cycle_days(item: SprintItem) -> float | None:
    """Días desde que la HU empezó a trabajarse hasta que quedó hecha."""
    if item.board_status != DONE or not item.started_at or not item.done_at:
        return None
    return round((item.done_at - item.started_at).total_seconds() / 86400, 1)


def _days(start: date, end: date) -> list[date]:
    return [start + timedelta(days=offset) for offset in range((end - start).days + 1)]


def burndown(sprint: Sprint, items: list[SprintItem], today: date) -> list[DayPoint]:
    """SP pendientes al cierre de cada día transcurrido del sprint."""
    total = sum(item.story_points for item in items)
    last_day = min(today, sprint.end_date)
    points = []
    for day in _days(sprint.start_date, last_day):
        done = sum(
            item.story_points
            for item in items
            if item.board_status == DONE and item.done_at and item.done_at.date() <= day
        )
        points.append(DayPoint(day=day, value=total - done))
    return points


def wip_trend(
    sprint: Sprint, items: list[SprintItem], events: list[SprintItemEvent], today: date
) -> list[DayPoint]:
    """HU en curso (en progreso o en revisión) al cierre de cada día,
    reconstruidas a partir de los movimientos del tablero."""
    by_item: dict[UUID, list[SprintItemEvent]] = {}
    for event in sorted(events, key=lambda e: e.changed_at):
        by_item.setdefault(event.sprint_item_id, []).append(event)

    def status_on(item: SprintItem, day: date) -> str:
        status = TODO
        for event in by_item.get(item.id, []):
            if event.changed_at.date() > day:
                break
            status = event.to_status
        return status

    last_day = min(today, sprint.end_date)
    return [
        DayPoint(day=day, value=sum(1 for item in items if status_on(item, day) in WIP_STATUSES))
        for day in _days(sprint.start_date, last_day)
    ]


def _summarize_sprint(
    sprint: Sprint,
    items: list[SprintItem],
    defects: list[Defect],
    moods: list[int],
) -> SprintSummary:
    completed = [item for item in items if item.completed]
    pending = [item for item in items if not item.completed] if sprint.status == CLOSED else []
    return SprintSummary(
        sprint_id=sprint.id,
        number=sprint.number,
        goal=sprint.goal,
        status=sprint.status,
        start_date=sprint.start_date,
        end_date=sprint.end_date,
        committed_points=sprint.committed_points,
        planned_points=sum(item.story_points for item in items),
        completed_points=sum(item.story_points for item in completed),
        completed_stories=len(completed),
        carry_over_stories=len(pending),
        carry_over_points=sum(item.story_points for item in pending),
        accepted=sum(1 for item in items if item.review_result == ACCEPTED),
        rejected=sum(1 for item in items if item.review_result == REJECTED),
        defects=len(defects),
        escaped_defects=sum(1 for defect in defects if defect.escaped),
        avg_cycle_days=_avg(d for item in items if (d := cycle_days(item)) is not None),
        avg_mood=_avg(moods),
    )


def _active_progress(
    sprint: Sprint,
    items: list[SprintItem],
    events: list[SprintItemEvent],
    dailies: list[tuple[date, DailyEntry]],
    today: date,
) -> ActiveSprintProgress:
    total = sum(item.story_points for item in items)
    done = sum(item.story_points for item in items if item.board_status == DONE)
    span = (sprint.end_date - sprint.start_date).days + 1
    elapsed = min(max((today - sprint.start_date).days + 1, 0), span)
    aging = [
        AgingItem(
            story_id=item.story_id,
            board_status=item.board_status,
            days=(today - item.started_at.date()).days,
        )
        for item in items
        if item.board_status in WIP_STATUSES
        and item.started_at
        and (today - item.started_at.date()).days > AGING_DAYS
    ]
    blockers = [
        Blocker(user_id=entry.user_id, day=day, text=entry.blockers.strip())
        for day, entry in dailies
        if entry.blockers and entry.blockers.strip()
    ]
    return ActiveSprintProgress(
        sprint_id=sprint.id,
        number=sprint.number,
        goal=sprint.goal,
        start_date=sprint.start_date,
        end_date=sprint.end_date,
        total_points=total,
        done_points=done,
        progress_percent=_percent(done, total) or 0,
        elapsed_percent=_percent(elapsed, span) or 0,
        overdue=today > sprint.end_date,
        status_counts={
            status: sum(1 for item in items if item.board_status == status)
            for status in BOARD_STATUSES
        },
        burndown=burndown(sprint, items, today),
        wip_trend=wip_trend(sprint, items, events, today),
        aging=sorted(aging, key=lambda a: -a.days),
        blockers=sorted(blockers, key=lambda b: b.day, reverse=True),
    )


def _health(retros: list[Ceremony], scores: list[HealthScore]) -> list[HealthDimension]:
    """Promedio por dimensión de la última retro con health check y de la anterior."""
    by_ceremony: dict[UUID, list[HealthScore]] = {}
    for score in scores:
        by_ceremony.setdefault(score.ceremony_id, []).append(score)
    scored = [retro for retro in retros if retro.id in by_ceremony]
    current = by_ceremony[scored[-1].id] if scored else []
    previous = by_ceremony[scored[-2].id] if len(scored) > 1 else []

    def dimension_avg(rows: list[HealthScore], dimension: str) -> float | None:
        return _avg(row.score for row in rows if row.dimension == dimension)

    return [
        HealthDimension(
            dimension=dimension,
            current=dimension_avg(current, dimension),
            previous=dimension_avg(previous, dimension),
        )
        for dimension in HEALTH_DIMENSIONS
    ]


def _member_metrics(
    user_id: UUID,
    items: list[SprintItem],
    dailies: list[tuple[date, DailyEntry]],
    assignees: dict[UUID, UUID | None],
) -> MemberMetrics:
    mine = [item for item in items if assignees.get(item.story_id) == user_id]
    completed = [item for item in mine if item.completed]
    my_dailies = [entry for _, entry in dailies if entry.user_id == user_id]
    return MemberMetrics(
        user_id=user_id,
        assigned_stories=len(mine),
        assigned_points=sum(item.story_points for item in mine),
        wip=sum(1 for item in mine if item.board_status in WIP_STATUSES),
        completed_stories=len(completed),
        completed_points=sum(item.story_points for item in completed),
        avg_cycle_days=_avg(d for item in mine if (d := cycle_days(item)) is not None),
        blockers=sum(1 for entry in my_dailies if entry.blockers and entry.blockers.strip()),
        avg_mood=_avg(entry.mood for entry in my_dailies),
        dailies=len(my_dailies),
    )


def compute_scrum_metrics(data: ScrumData) -> ScrumMetrics:
    sprints = sorted(data.sprints, key=lambda s: s.number)
    items_by_sprint: dict[UUID, list[SprintItem]] = {s.id: [] for s in sprints}
    for item in data.items:
        items_by_sprint.setdefault(item.sprint_id, []).append(item)
    item_sprint = {item.id: item.sprint_id for item in data.items}
    events_by_sprint: dict[UUID, list[SprintItemEvent]] = {}
    for event in data.events:
        events_by_sprint.setdefault(item_sprint.get(event.sprint_item_id), []).append(event)
    defects_by_sprint: dict[UUID, list[Defect]] = {}
    for defect in data.defects:
        defects_by_sprint.setdefault(defect.sprint_id, []).append(defect)

    ceremonies = {ceremony.id: ceremony for ceremony in data.ceremonies}
    dailies_by_sprint: dict[UUID, list[tuple[date, DailyEntry]]] = {}
    for entry in data.daily_entries:
        ceremony = ceremonies.get(entry.ceremony_id)
        if ceremony and ceremony.type == DAILY:
            dailies_by_sprint.setdefault(ceremony.sprint_id, []).append(
                (ceremony.held_on, entry)
            )

    summaries = [
        _summarize_sprint(
            sprint,
            items_by_sprint[sprint.id],
            defects_by_sprint.get(sprint.id, []),
            [entry.mood for _, entry in dailies_by_sprint.get(sprint.id, [])],
        )
        for sprint in sprints
    ]

    active_sprint = next((s for s in sprints if s.status == ACTIVE), None)
    started = [s for s in sprints if s.status != PLANNED]
    current = active_sprint or (started[-1] if started else None)
    current_items = items_by_sprint.get(current.id, []) if current else []
    current_dailies = dailies_by_sprint.get(current.id, []) if current else []

    active = (
        _active_progress(
            active_sprint,
            items_by_sprint[active_sprint.id],
            events_by_sprint.get(active_sprint.id, []),
            dailies_by_sprint.get(active_sprint.id, []),
            data.today,
        )
        if active_sprint
        else None
    )

    closed = [summary for summary in summaries if summary.status == CLOSED]
    recent = closed[-VELOCITY_WINDOW:]
    velocity_avg = _avg(summary.completed_points for summary in recent)
    committed = sum(summary.committed_points for summary in closed)
    cycles = [d for item in data.items if (d := cycle_days(item)) is not None]

    accepted = sum(summary.accepted for summary in summaries)
    rejected = sum(summary.rejected for summary in summaries)
    closed_items = sum(len(items_by_sprint[summary.sprint_id]) for summary in closed)

    # Ánimo del sprint actual frente al sprint anterior con dailies.
    with_mood = [summary for summary in summaries if summary.avg_mood is not None]
    current_mood = next(
        (s.avg_mood for s in with_mood if current and s.sprint_id == current.id), None
    )
    previous_mood = next(
        (
            s.avg_mood
            for s in reversed(with_mood)
            if current and s.number < current.number
        ),
        None,
    )
    sprint_order = {sprint.id: sprint.number for sprint in sprints}
    retros = sorted(
        (c for c in data.ceremonies if c.type == RETRO),
        key=lambda c: (sprint_order.get(c.sprint_id, 0), c.held_on),
    )

    return ScrumMetrics(
        current_sprint_id=current.id if current else None,
        sprints=summaries,
        active=active,
        flow=FlowMetrics(
            wip=sum(1 for item in current_items if item.board_status in WIP_STATUSES)
            if active_sprint
            else 0,
            avg_cycle_days=_avg(cycles),
            median_cycle_days=round(median(cycles), 1) if cycles else None,
            avg_throughput=_avg(summary.completed_stories for summary in closed),
        ),
        velocity=VelocityMetrics(
            average=velocity_avg,
            say_do_percent=_percent(sum(s.completed_points for s in closed), committed),
            suggested_capacity=round(velocity_avg) if velocity_avg else DEFAULT_VELOCITY,
        ),
        quality=QualityMetrics(
            acceptance_percent=_percent(accepted, accepted + rejected),
            accepted=accepted,
            rejected=rejected,
            defects=len(data.defects),
            escaped_defects=sum(1 for defect in data.defects if defect.escaped),
            open_defects=sum(1 for defect in data.defects if defect.resolved_at is None),
            carry_over_percent=_percent(
                sum(summary.carry_over_stories for summary in closed), closed_items
            ),
        ),
        team=TeamHealth(
            avg_mood=current_mood,
            previous_mood=previous_mood,
            health=_health(retros, data.health_scores),
        ),
        members=[
            _member_metrics(user_id, current_items, current_dailies, data.assignees)
            for user_id in data.member_ids
        ],
    )
