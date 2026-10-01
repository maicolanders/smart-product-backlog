from abc import ABC, abstractmethod

from src.domain.models.user_story import UserStory


class UserStoryRepositoryInterface(ABC):
    @abstractmethod
    async def create(self, story: UserStory) -> UserStory:
        pass

    @abstractmethod
    async def get_by_id(self, story_id: str) -> UserStory | None:
        pass

    @abstractmethod
    async def list_by_epic_ids(self, epic_ids: list[str]) -> list[UserStory]:
        pass

    @abstractmethod
    async def update(self, story: UserStory) -> UserStory:
        pass

    @abstractmethod
    async def delete(self, story_id: str) -> None:
        pass
