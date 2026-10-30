from uuid import UUID

from src.application.use_cases.prioritization_support import (
    current_method,
    load_project_stories,
)
from src.domain.exceptions import EntityNotFoundException
from src.domain.models.epic import Epic
from src.domain.models.estimation import Estimation
from src.domain.models.prioritization import Prioritization
from src.domain.models.user_story import UserStory
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface

ReviewRow = tuple[Epic, UserStory, Estimation | None, Prioritization | None]


class GetPrioritizationReviewUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        estimation_repository: EstimationRepositoryInterface,
        prioritization_repository: PrioritizationRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.estimation_repository = estimation_repository
        self.prioritization_repository = prioritization_repository

    async def execute(self, project_id: UUID) -> tuple[str, list[ReviewRow]]:
        """Devuelve el método vigente y las HU en orden de prioridad (las aún
        no priorizadas, al final)."""
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        epics_by_id, stories = await load_project_stories(
            project_id, self.epic_repository, self.user_story_repository
        )
        story_ids = [str(s.id) for s in stories]
        estimations = await self.estimation_repository.get_by_story_ids(story_ids)
        prioritizations = await self.prioritization_repository.get_by_story_ids(story_ids)

        rows = [
            (
                epics_by_id[s.epic_id],
                s,
                estimations.get(str(s.id)),
                prioritizations.get(str(s.id)),
            )
            for s in stories
        ]

        def position(row: ReviewRow) -> int:
            prioritization = row[3]
            if prioritization and prioritization.priority is not None:
                return prioritization.priority
            return len(rows) + 1

        return current_method(project), sorted(rows, key=position)
