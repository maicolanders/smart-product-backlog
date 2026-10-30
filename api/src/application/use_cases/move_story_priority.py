from typing import Literal
from uuid import UUID

from src.application.use_cases.estimation_support import get_project_story
from src.application.use_cases.prioritization_support import (
    ensure_stage_open,
    load_project_stories,
)
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
)
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface


class MoveStoryPriorityUseCase:
    """Reordenamiento manual (HITL 4): intercambia la posición de una HU con
    la de su vecina, sin tocar los puntajes calculados."""

    def __init__(
        self,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        prioritization_repository: PrioritizationRepositoryInterface,
    ):
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.prioritization_repository = prioritization_repository

    async def execute(
        self, project_id: UUID, story_id: UUID, direction: Literal["up", "down"]
    ) -> None:
        _, story = await get_project_story(
            project_id, story_id, self.user_story_repository, self.epic_repository
        )
        ensure_stage_open(story)

        _, stories = await load_project_stories(
            project_id, self.epic_repository, self.user_story_repository
        )
        prioritizations = await self.prioritization_repository.get_by_story_ids(
            [str(s.id) for s in stories]
        )
        ordered = sorted(
            (p for p in prioritizations.values() if p.priority is not None),
            key=lambda p: p.priority,
        )
        index = next((i for i, p in enumerate(ordered) if p.story_id == story_id), None)
        if index is None:
            raise EntityNotFoundException("Esta historia aún no tiene una posición asignada.")

        neighbor = index - 1 if direction == "up" else index + 1
        if not 0 <= neighbor < len(ordered):
            raise BusinessRuleViolationException(
                "La historia ya está en el extremo de la lista."
            )

        moved, other = ordered[index], ordered[neighbor]
        moved.priority, other.priority = other.priority, moved.priority
        moved.adjusted_by_user = True
        await self.prioritization_repository.upsert_many([moved, other])
