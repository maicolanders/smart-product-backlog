from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface


class DeleteUserStoryUseCase:
    def __init__(self, user_story_repository: UserStoryRepositoryInterface):
        self.user_story_repository = user_story_repository

    async def execute(self, story_id: UUID) -> None:
        story = await self.user_story_repository.get_by_id(str(story_id))
        if not story:
            raise EntityNotFoundException(f"Historia {story_id} no encontrada")
        await self.user_story_repository.delete(str(story_id))
