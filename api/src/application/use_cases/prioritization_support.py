"""Piezas compartidas por los casos de uso de la etapa 4 (priorización)."""

from uuid import UUID

from src.domain.exceptions import BusinessRuleViolationException
from src.domain.models.epic import Epic
from src.domain.models.estimation import Estimation
from src.domain.models.prioritization import Prioritization
from src.domain.models.project import Project
from src.domain.models.user_story import ESTIMATED, FINAL, PRIORITIZED, UserStory
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
)
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.effort_calculator import job_size
from src.domain.services.priority_calculator import (
    DEFAULT_METHOD,
    METHODS,
    PriorityInput,
    rank_stories,
)

METHOD_SETTING = "prioritization_method"


def current_method(project: Project) -> str:
    method = project.settings.get(METHOD_SETTING)
    return method if method in METHODS else DEFAULT_METHOD


def ensure_stage_open(story: UserStory) -> None:
    if story.status != ESTIMATED:
        raise BusinessRuleViolationException(
            "Solo se puede ajustar la prioridad mientras la etapa 4 está abierta."
        )


async def load_project_stories(
    project_id: UUID,
    epic_repository: EpicRepositoryInterface,
    user_story_repository: UserStoryRepositoryInterface,
) -> tuple[dict[UUID, Epic], list[UserStory]]:
    """Épicas del proyecto y sus HU que ya pasaron la etapa 3 (incluidas las
    que ya cerraron etapas posteriores)."""
    epics = await epic_repository.list_by_project(str(project_id))
    stories = await user_story_repository.list_by_epic_ids([str(epic.id) for epic in epics])
    return {epic.id: epic for epic in epics}, [
        s for s in stories if s.status in (ESTIMATED, PRIORITIZED, FINAL)
    ]


async def recompute_order(
    project_id: UUID,
    method: str,
    epic_repository: EpicRepositoryInterface,
    user_story_repository: UserStoryRepositoryInterface,
    estimation_repository: EstimationRepositoryInterface,
    prioritization_repository: PrioritizationRepositoryInterface,
    changed: list[Prioritization] | None = None,
) -> None:
    """Recalcula puntaje y posición de todas las HU con el método vigente.
    `changed` trae priorizaciones nuevas o editadas que aún no se guardaron.
    El orden calculado reemplaza cualquier reordenamiento manual previo."""
    _, stories = await load_project_stories(project_id, epic_repository, user_story_repository)
    story_ids = [str(s.id) for s in stories]
    estimations: dict[str, Estimation] = await estimation_repository.get_by_story_ids(story_ids)
    prioritizations = await prioritization_repository.get_by_story_ids(story_ids)
    prioritizations.update({str(p.story_id): p for p in changed or []})

    # Las HU sin datos completos quedan al final en su orden anterior.
    current = sorted(
        prioritizations.values(), key=lambda p: (p.priority is None, p.priority or 0)
    )
    ranking = rank_stories(
        method,
        [
            PriorityInput(
                story_id=str(p.story_id),
                values={f.key: f.value for f in p.factors},
                moscow=p.moscow,
                job_size=(
                    job_size(estimation.effort, estimation.story_points)
                    if (estimation := estimations.get(str(p.story_id)))
                    else None
                ),
            )
            for p in current
        ],
    )

    updated = []
    for position, (story_id, score) in enumerate(ranking, start=1):
        prioritization = prioritizations[story_id]
        prioritization.method = method
        prioritization.score = score
        prioritization.priority = position
        updated.append(prioritization)
    await prioritization_repository.upsert_many(updated)
