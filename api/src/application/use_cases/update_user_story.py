from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.user_story import UserStory
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface


class UpdateUserStoryUseCase:
    def __init__(self, user_story_repository: UserStoryRepositoryInterface):
        self.user_story_repository = user_story_repository

    async def execute(
        self,
        story_id: UUID,
        role: str | None,
        need: str | None,
        benefit: str | None,
        acceptance_criteria: list[str] | None = None,
    ) -> UserStory:
        story = await self.user_story_repository.get_by_id(str(story_id))
        if not story:
            raise EntityNotFoundException(f"Historia {story_id} no encontrada")
        story.role = role
        story.need = need
        story.benefit = benefit
        # None = no se enviaron criterios: se conservan los que ya tenía.
        if acceptance_criteria is not None:
            story.acceptance_criteria = [
                criterion.strip() for criterion in acceptance_criteria if criterion.strip()
            ]
        return await self.user_story_repository.update(story)
