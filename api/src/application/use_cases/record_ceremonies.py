"""Registro de ceremonias del sprint: Daily, notas de Planning/Review/Retro,
items y health check de la Retro, y defectos."""

import uuid
from dataclasses import dataclass
from datetime import date
from uuid import UUID

from src.application.use_cases.scrum_support import (
    ensure_started,
    get_project_sprint,
    load_member_names,
    utc_now,
    utc_today,
)
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.ceremony import (
    DAILY,
    HEALTH_DIMENSIONS,
    MAX_SCORE,
    MIN_SCORE,
    PLANNING,
    RETRO,
    Ceremony,
    DailyEntry,
    HealthScore,
    RetroItem,
)
from src.domain.models.defect import Defect
from src.domain.models.sprint import ACTIVE, Sprint
from src.domain.repositories.ceremony_repository import CeremonyRepositoryInterface
from src.domain.repositories.defect_repository import DefectRepositoryInterface
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.sprint_repository import SprintRepositoryInterface
from src.domain.repositories.user_repository import UserRepositoryInterface


def _clean(value: str | None) -> str | None:
    return (value or "").strip() or None


async def _get_or_create(
    repository: CeremonyRepositoryInterface,
    sprint: Sprint,
    type: str,
    user_id: UUID,
    held_on: date | None = None,
) -> Ceremony:
    ceremony = await repository.find(str(sprint.id), type, held_on)
    if ceremony:
        return ceremony
    return await repository.save(
        Ceremony(
            id=uuid.uuid4(),
            sprint_id=sprint.id,
            type=type,
            held_on=held_on or utc_today(),
            created_by=user_id,
        )
    )


class _CeremonyUseCase:
    def __init__(
        self,
        sprint_repository: SprintRepositoryInterface,
        ceremony_repository: CeremonyRepositoryInterface,
    ):
        self.sprint_repository = sprint_repository
        self.ceremony_repository = ceremony_repository


# ---- Daily ----


@dataclass
class DailyView:
    day: date
    entries: list[DailyEntry]
    member_names: dict[UUID, str]


class GetDailyUseCase(_CeremonyUseCase):
    def __init__(
        self,
        sprint_repository: SprintRepositoryInterface,
        ceremony_repository: CeremonyRepositoryInterface,
        member_repository: ProjectMemberRepositoryInterface,
        user_repository: UserRepositoryInterface,
    ):
        super().__init__(sprint_repository, ceremony_repository)
        self.member_repository = member_repository
        self.user_repository = user_repository

    async def execute(self, project_id: UUID, sprint_id: UUID, day: date) -> DailyView:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        ceremony = await self.ceremony_repository.find(str(sprint.id), DAILY, day)
        entries = (
            await self.ceremony_repository.list_daily_entries([str(ceremony.id)])
            if ceremony
            else []
        )
        names = await load_member_names(self.member_repository, self.user_repository, project_id)
        return DailyView(day=day, entries=entries, member_names=names)


class SaveDailyEntryUseCase(_CeremonyUseCase):
    """Cada integrante registra (o corrige) su propia Daily del día."""

    async def execute(
        self,
        project_id: UUID,
        sprint_id: UUID,
        user_id: UUID,
        day: date,
        yesterday: str | None,
        today: str | None,
        blockers: str | None,
        mood: int,
    ) -> DailyEntry:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        if sprint.status != ACTIVE:
            raise BusinessRuleViolationException("La Daily solo se registra en un sprint en curso.")
        if day > utc_today() or day < sprint.start_date:
            raise BusinessRuleViolationException(
                "La fecha de la Daily debe estar dentro del sprint y no ser futura."
            )
        ceremony = await _get_or_create(self.ceremony_repository, sprint, DAILY, user_id, day)
        return await self.ceremony_repository.save_daily_entry(
            DailyEntry(
                id=uuid.uuid4(),
                ceremony_id=ceremony.id,
                user_id=user_id,
                yesterday=_clean(yesterday),
                today=_clean(today),
                blockers=_clean(blockers),
                mood=mood,
            )
        )


# ---- Notas de Planning / Review / Retro ----


class SaveCeremonyNotesUseCase(_CeremonyUseCase):
    async def execute(
        self, project_id: UUID, sprint_id: UUID, user_id: UUID, type: str, notes: str | None
    ) -> Ceremony:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        if type != PLANNING:
            ensure_started(sprint)
        ceremony = await _get_or_create(self.ceremony_repository, sprint, type, user_id)
        ceremony.notes = _clean(notes)
        return await self.ceremony_repository.save(ceremony)


# ---- Retrospectiva ----


@dataclass
class RetroView:
    notes: str | None
    items: list[RetroItem]
    my_scores: dict[str, int]
    team_scores: dict[str, float]
    respondents: int
    member_names: dict[UUID, str]


class GetRetroUseCase(_CeremonyUseCase):
    def __init__(
        self,
        sprint_repository: SprintRepositoryInterface,
        ceremony_repository: CeremonyRepositoryInterface,
        member_repository: ProjectMemberRepositoryInterface,
        user_repository: UserRepositoryInterface,
    ):
        super().__init__(sprint_repository, ceremony_repository)
        self.member_repository = member_repository
        self.user_repository = user_repository

    async def execute(self, project_id: UUID, sprint_id: UUID, user_id: UUID) -> RetroView:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        names = await load_member_names(self.member_repository, self.user_repository, project_id)
        ceremony = await self.ceremony_repository.find(str(sprint.id), RETRO)
        if not ceremony:
            return RetroView(None, [], {}, {}, 0, names)

        items = await self.ceremony_repository.list_retro_items(str(ceremony.id))
        scores = await self.ceremony_repository.list_health_scores([str(ceremony.id)])
        team: dict[str, float] = {}
        for dimension in HEALTH_DIMENSIONS:
            values = [s.score for s in scores if s.dimension == dimension]
            if values:
                team[dimension] = round(sum(values) / len(values), 1)
        return RetroView(
            notes=ceremony.notes,
            items=items,
            my_scores={s.dimension: s.score for s in scores if s.user_id == user_id},
            team_scores=team,
            respondents=len({s.user_id for s in scores}),
            member_names=names,
        )


class AddRetroItemUseCase(_CeremonyUseCase):
    async def execute(
        self,
        project_id: UUID,
        sprint_id: UUID,
        user_id: UUID,
        category: str,
        text: str,
        owner_id: UUID | None,
    ) -> RetroItem:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        ensure_started(sprint)
        if not text.strip():
            raise BusinessRuleViolationException("Escribe el contenido del punto.")
        ceremony = await _get_or_create(self.ceremony_repository, sprint, RETRO, user_id)
        return await self.ceremony_repository.add_retro_item(
            RetroItem(
                id=uuid.uuid4(),
                ceremony_id=ceremony.id,
                category=category,
                text=text.strip(),
                owner_id=owner_id,
            )
        )


class _RetroItemUseCase(_CeremonyUseCase):
    async def _get_item(self, project_id: UUID, sprint_id: UUID, item_id: UUID) -> RetroItem:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        item = await self.ceremony_repository.get_retro_item(str(item_id))
        ceremony = await self.ceremony_repository.find(str(sprint.id), RETRO)
        if not item or not ceremony or item.ceremony_id != ceremony.id:
            raise EntityNotFoundException(f"Punto de la retro {item_id} no encontrado")
        return item


class UpdateRetroItemUseCase(_RetroItemUseCase):
    async def execute(
        self, project_id: UUID, sprint_id: UUID, item_id: UUID, done: bool
    ) -> RetroItem:
        item = await self._get_item(project_id, sprint_id, item_id)
        item.done = done
        return await self.ceremony_repository.update_retro_item(item)


class DeleteRetroItemUseCase(_RetroItemUseCase):
    async def execute(self, project_id: UUID, sprint_id: UUID, item_id: UUID) -> None:
        item = await self._get_item(project_id, sprint_id, item_id)
        await self.ceremony_repository.delete_retro_item(str(item.id))


class SaveHealthCheckUseCase(_CeremonyUseCase):
    """Health check del integrante en la retro (reemplaza su respuesta)."""

    async def execute(
        self, project_id: UUID, sprint_id: UUID, user_id: UUID, scores: dict[str, int]
    ) -> None:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        ensure_started(sprint)
        unknown = set(scores) - set(HEALTH_DIMENSIONS)
        if unknown:
            raise BusinessRuleViolationException(f"Dimensiones no válidas: {', '.join(unknown)}")
        if any(not MIN_SCORE <= score <= MAX_SCORE for score in scores.values()):
            raise BusinessRuleViolationException("Cada puntaje debe estar entre 1 y 5.")
        ceremony = await _get_or_create(self.ceremony_repository, sprint, RETRO, user_id)
        await self.ceremony_repository.replace_health_scores(
            str(ceremony.id),
            str(user_id),
            [
                HealthScore(
                    id=uuid.uuid4(),
                    ceremony_id=ceremony.id,
                    user_id=user_id,
                    dimension=dimension,
                    score=score,
                )
                for dimension, score in scores.items()
            ],
        )


# ---- Defectos ----


class _DefectUseCase:
    def __init__(
        self,
        sprint_repository: SprintRepositoryInterface,
        defect_repository: DefectRepositoryInterface,
    ):
        self.sprint_repository = sprint_repository
        self.defect_repository = defect_repository


class ListDefectsUseCase(_DefectUseCase):
    async def execute(self, project_id: UUID, sprint_id: UUID) -> list[Defect]:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        return await self.defect_repository.list_by_sprints([str(sprint.id)])


class CreateDefectUseCase(_DefectUseCase):
    async def execute(
        self,
        project_id: UUID,
        sprint_id: UUID,
        title: str,
        severity: str,
        escaped: bool,
        story_id: UUID | None,
    ) -> Defect:
        sprint = await get_project_sprint(self.sprint_repository, project_id, sprint_id)
        ensure_started(sprint)
        if not title.strip():
            raise BusinessRuleViolationException("Describe el defecto.")
        if story_id:
            items = await self.sprint_repository.list_items([str(sprint.id)])
            if story_id not in {item.story_id for item in items}:
                raise BusinessRuleViolationException("La HU indicada no pertenece al sprint.")
        return await self.defect_repository.create(
            Defect(
                id=uuid.uuid4(),
                sprint_id=sprint.id,
                story_id=story_id,
                title=title.strip(),
                severity=severity,
                escaped=escaped,
            )
        )


class UpdateDefectUseCase(_DefectUseCase):
    async def execute(
        self,
        project_id: UUID,
        defect_id: UUID,
        resolved: bool | None,
        escaped: bool | None,
    ) -> Defect:
        defect = await self.defect_repository.get_by_id(str(defect_id))
        if defect:
            await get_project_sprint(self.sprint_repository, project_id, defect.sprint_id)
        else:
            raise EntityNotFoundException(f"Defecto {defect_id} no encontrado")
        if resolved is not None:
            defect.resolved_at = (defect.resolved_at or utc_now()) if resolved else None
        if escaped is not None:
            defect.escaped = escaped
        return await self.defect_repository.update(defect)
