"""Sprints del proyecto: Planning, tablero del sprint y cierre."""

import uuid
from dataclasses import dataclass
from datetime import date
from uuid import UUID

from src.application.use_cases.get_final_backlog import GetFinalBacklogUseCase
from src.application.use_cases.scrum_support import (
    get_project_sprint,
    load_backlog_items,
    load_member_names,
    utc_now,
    utc_today,
)
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.ceremony import DAILY, PLANNING, Ceremony
from src.domain.models.sprint import (
    ACTIVE,
    CLOSED,
    DONE,
    OPEN_STATUSES,
    PLANNED,
    TODO,
    Sprint,
    SprintItem,
    SprintItemEvent,
)
from src.domain.repositories.ceremony_repository import CeremonyRepositoryInterface
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.sprint_repository import SprintRepositoryInterface
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.domain.services.backlog_consolidator import BacklogItem
from src.domain.services.scrum_metrics import (
    ScrumData,
    SprintSummary,
    compute_scrum_metrics,
)

_MAX_SPRINT_DAYS = 31


@dataclass
class AvailableStory:
    item: BacklogItem
    # La HU ya pasó por un sprint anterior sin completarse.
    carried_over: bool


@dataclass
class ScrumOverview:
    sprints: list[SprintSummary]
    available: list[AvailableStory]
    suggested_capacity: int


@dataclass
class BoardEntry:
    item: SprintItem
    story: BacklogItem | None


@dataclass
class SprintBoard:
    sprint: Sprint
    entries: list[BoardEntry]
    member_names: dict[UUID, str]
    notes: dict[str, str | None]


def _available_stories(
    backlog: dict[UUID, BacklogItem], sprints: list[Sprint], items: list[SprintItem]
) -> list[AvailableStory]:
    """HU del backlog final que no están en un sprint abierto ni se
    completaron en uno cerrado, en orden de prioridad."""
    status_by_sprint = {sprint.id: sprint.status for sprint in sprints}
    blocked: set[UUID] = set()
    seen: set[UUID] = set()
    for item in items:
        seen.add(item.story_id)
        if status_by_sprint.get(item.sprint_id) in OPEN_STATUSES or item.completed:
            blocked.add(item.story_id)
    ordered = sorted(
        backlog.values(), key=lambda b: (b.priority is None, b.priority or 0)
    )
    return [
        AvailableStory(item=story, carried_over=story.story.id in seen)
        for story in ordered
        if story.story.id not in blocked
    ]


class GetScrumOverviewUseCase:
    def __init__(
        self,
        sprint_repository: SprintRepositoryInterface,
        get_final_backlog: GetFinalBacklogUseCase,
    ):
        self.sprint_repository = sprint_repository
        self.get_final_backlog = get_final_backlog

    async def execute(self, project_id: UUID) -> ScrumOverview:
        backlog = await load_backlog_items(self.get_final_backlog, project_id)
        sprints = await self.sprint_repository.list_by_project(str(project_id))
        items = await self.sprint_repository.list_items([str(s.id) for s in sprints])
        metrics = compute_scrum_metrics(
            ScrumData(
                sprints=sprints,
                items=items,
                events=[],
                ceremonies=[],
                daily_entries=[],
                health_scores=[],
                defects=[],
                assignees={},
                member_ids=[],
                today=utc_today(),
            )
        )
        return ScrumOverview(
            sprints=metrics.sprints,
            available=_available_stories(backlog, sprints, items),
            suggested_capacity=metrics.velocity.suggested_capacity,
        )


class CreateSprintUseCase:
    """Sprint Planning: objetivo, fechas y HU comprometidas."""

    def __init__(
        self,
        sprint_repository: SprintRepositoryInterface,
        ceremony_repository: CeremonyRepositoryInterface,
        get_final_backlog: GetFinalBacklogUseCase,
    ):
        self.sprint_repository = sprint_repository
        self.ceremony_repository = ceremony_repository
        self.get_final_backlog = get_final_backlog

    async def execute(
        self,
        project_id: UUID,
        user_id: UUID,
        goal: str | None,
        start_date: date,
        end_date: date,
        story_ids: list[UUID],
        notes: str | None,
    ) -> Sprint:
        if end_date < start_date:
            raise BusinessRuleViolationException("La fecha de fin debe ser posterior al inicio.")
        if (end_date - start_date).days + 1 > _MAX_SPRINT_DAYS:
            raise BusinessRuleViolationException("Un sprint no puede durar más de 31 días.")
        if not story_ids:
            raise BusinessRuleViolationException("Selecciona al menos una HU para el sprint.")

        backlog = await load_backlog_items(self.get_final_backlog, project_id)
        sprints = await self.sprint_repository.list_by_project(str(project_id))
        items = await self.sprint_repository.list_items([str(s.id) for s in sprints])
        available = {a.item.story.id: a for a in _available_stories(backlog, sprints, items)}
        missing = [story_id for story_id in set(story_ids) if story_id not in available]
        if missing:
            raise BusinessRuleViolationException(
                "Algunas HU no están disponibles: ya están en otro sprint, se completaron "
                "o no pertenecen al backlog final."
            )

        sprint = Sprint(
            id=uuid.uuid4(),
            project_id=project_id,
            number=max((s.number for s in sprints), default=0) + 1,
            goal=(goal or "").strip() or None,
            start_date=start_date,
            end_date=end_date,
        )
        sprint_items = [
            SprintItem(
                id=uuid.uuid4(),
                sprint_id=sprint.id,
                story_id=story_id,
                story_points=available[story_id].item.story_points,
                carried_over=available[story_id].carried_over,
            )
            for story_id in dict.fromkeys(story_ids)
        ]
        created = await self.sprint_repository.create(sprint, sprint_items)
        await self.ceremony_repository.save(
            Ceremony(
                id=uuid.uuid4(),
                sprint_id=created.id,
                type=PLANNING,
                held_on=utc_today(),
                notes=(notes or "").strip() or None,
                created_by=user_id,
            )
        )
        return created


class DeleteSprintUseCase:
    def __init__(self, sprint_repository: SprintRepositoryInterface):
        self.sprint_repository = sprint_repository

    async def execute(self, project_id: UUID, sprint_id: UUID) -> None:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        if sprint.status != PLANNED:
            raise BusinessRuleViolationException("Solo se puede eliminar un sprint sin iniciar.")
        await self.sprint_repository.delete(str(sprint.id))


class StartSprintUseCase:
    def __init__(self, sprint_repository: SprintRepositoryInterface):
        self.sprint_repository = sprint_repository

    async def execute(self, project_id: UUID, sprint_id: UUID) -> Sprint:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        if sprint.status != PLANNED:
            raise BusinessRuleViolationException("El sprint ya fue iniciado.")
        sprints = await self.sprint_repository.list_by_project(str(project_id))
        if any(other.status == ACTIVE for other in sprints):
            raise BusinessRuleViolationException(
                "Ya hay un sprint en curso. Ciérralo antes de iniciar otro."
            )
        items = await self.sprint_repository.list_items([str(sprint.id)])
        sprint.status = ACTIVE
        sprint.committed_points = sum(item.story_points for item in items)
        return await self.sprint_repository.update(sprint)


class CloseSprintUseCase:
    """Cierra el sprint: lo no completado queda como arrastre y vuelve a
    estar disponible para el siguiente Planning."""

    def __init__(self, sprint_repository: SprintRepositoryInterface):
        self.sprint_repository = sprint_repository

    async def execute(self, project_id: UUID, sprint_id: UUID) -> Sprint:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        if sprint.status != ACTIVE:
            raise BusinessRuleViolationException("Solo se puede cerrar un sprint en curso.")
        sprint.status = CLOSED
        return await self.sprint_repository.update(sprint)


class GetSprintBoardUseCase:
    def __init__(
        self,
        sprint_repository: SprintRepositoryInterface,
        ceremony_repository: CeremonyRepositoryInterface,
        get_final_backlog: GetFinalBacklogUseCase,
        member_repository: ProjectMemberRepositoryInterface,
        user_repository: UserRepositoryInterface,
    ):
        self.sprint_repository = sprint_repository
        self.ceremony_repository = ceremony_repository
        self.get_final_backlog = get_final_backlog
        self.member_repository = member_repository
        self.user_repository = user_repository

    async def execute(self, project_id: UUID, sprint_id: UUID) -> SprintBoard:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        backlog = await load_backlog_items(self.get_final_backlog, project_id)
        items = await self.sprint_repository.list_items([str(sprint.id)])
        entries = sorted(
            (BoardEntry(item=item, story=backlog.get(item.story_id)) for item in items),
            key=lambda e: (
                e.story is None or e.story.priority is None,
                e.story.priority if e.story and e.story.priority else 0,
            ),
        )
        ceremonies = await self.ceremony_repository.list_by_sprints([str(sprint.id)])
        return SprintBoard(
            sprint=sprint,
            entries=entries,
            member_names=await load_member_names(
                self.member_repository, self.user_repository, project_id
            ),
            notes={c.type: c.notes for c in ceremonies if c.type != DAILY},
        )


class UpdateSprintItemUseCase:
    """Mueve una HU por el tablero (registra el evento) o anota el
    resultado de la Sprint Review."""

    def __init__(self, sprint_repository: SprintRepositoryInterface):
        self.sprint_repository = sprint_repository

    async def execute(
        self,
        project_id: UUID,
        sprint_id: UUID,
        item_id: UUID,
        user_id: UUID,
        board_status: str | None = None,
        review_result: str | None = None,
        clear_review: bool = False,
    ) -> SprintItem:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        if sprint.status != ACTIVE:
            raise BusinessRuleViolationException("Solo se modifican HU de un sprint en curso.")
        item = await self.sprint_repository.get_item(str(item_id))
        if not item or item.sprint_id != sprint.id:
            raise EntityNotFoundException(f"HU del sprint {item_id} no encontrada")

        event = None
        if board_status and board_status != item.board_status:
            now = utc_now()
            event = SprintItemEvent(
                id=uuid.uuid4(),
                sprint_item_id=item.id,
                from_status=item.board_status,
                to_status=board_status,
                changed_by=user_id,
                changed_at=now,
            )
            if board_status != TODO and item.started_at is None:
                item.started_at = now
            if board_status == DONE:
                item.done_at = now
            else:
                item.done_at = None
                item.review_result = None
            item.board_status = board_status

        if review_result or clear_review:
            if item.board_status != DONE:
                raise BusinessRuleViolationException(
                    "Solo se revisan en la Review las HU que están en Hecho."
                )
            item.review_result = review_result

        return await self.sprint_repository.update_item(item, event)
