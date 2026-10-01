from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.epic import Epic
from src.domain.models.user_story import UserStory
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface


class GetProjectBacklogUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository

    async def execute(self, project_id: UUID) -> list[tuple[Epic, list[UserStory]]]:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        epics = await self.epic_repository.list_by_project(str(project_id))
        stories = await self.user_story_repository.list_by_epic_ids(
            [str(epic.id) for epic in epics]
        )
        stories_by_epic: dict[UUID, list[UserStory]] = {epic.id: [] for epic in epics}
        for story in stories:
            stories_by_epic.setdefault(story.epic_id, []).append(story)

        return [(epic, stories_by_epic.get(epic.id, [])) for epic in epics]
