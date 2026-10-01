from uuid import UUID, uuid4

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.classification import Classification
from src.domain.models.user_story import UserStory
from src.domain.repositories.classification_repository import (
    ClassificationRepositoryInterface,
)
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface


class UpdateStoryClassificationUseCase:
    def __init__(
        self,
        user_story_repository: UserStoryRepositoryInterface,
        classification_repository: ClassificationRepositoryInterface,
    ):
        self.user_story_repository = user_story_repository
        self.classification_repository = classification_repository

    async def execute(
        self,
        story_id: UUID,
        story_type: str,
        justification: str | None,
        assignee_id: UUID | None,
    ) -> UserStory:
        story = await self.user_story_repository.get_by_id(str(story_id))
        if not story:
            raise EntityNotFoundException(f"Historia {story_id} no encontrada")

        story.story_type = story_type
        story.assignee_id = assignee_id
        updated = await self.user_story_repository.update(story)

        await self.classification_repository.upsert(
            Classification(
                id=uuid4(), story_id=story_id, type=story_type, justification=justification
            )
        )
        return updated
