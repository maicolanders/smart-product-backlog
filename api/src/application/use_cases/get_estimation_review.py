from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.epic import Epic
from src.domain.models.estimation import Estimation
from src.domain.models.user_story import CLASSIFIED, ESTIMATED, FINAL, PRIORITIZED, UserStory
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface


class GetEstimationReviewUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        estimation_repository: EstimationRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.estimation_repository = estimation_repository

    async def execute(
        self, project_id: UUID
    ) -> list[tuple[Epic, UserStory, Estimation | None]]:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        epics = await self.epic_repository.list_by_project(str(project_id))
        epics_by_id = {epic.id: epic for epic in epics}
        stories = [
            story
            for story in await self.user_story_repository.list_by_epic_ids(
                [str(epic.id) for epic in epics]
            )
            if story.status in (CLASSIFIED, ESTIMATED, PRIORITIZED, FINAL)
            and story.epic_id in epics_by_id
        ]
        estimations = await self.estimation_repository.get_by_story_ids(
            [str(story.id) for story in stories]
        )

        return [
            (epics_by_id[story.epic_id], story, estimations.get(str(story.id)))
            for story in stories
        ]
