from src.domain.models.user import User
from src.domain.repositories.user_repository import UserRepositoryInterface


class SearchUserByEmailUseCase:
    def __init__(self, repository: UserRepositoryInterface):
        self.repository = repository

    async def execute(self, email: str) -> User | None:
        return await self.repository.get_by_email(email)
