from abc import ABC, abstractmethod

from src.domain.models.user import User


class UserRepositoryInterface(ABC):
    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        pass

    @abstractmethod
    async def get_by_id(self, user_id: str) -> User | None:
        pass

    @abstractmethod
    async def create(self, user: User) -> User:
        pass
