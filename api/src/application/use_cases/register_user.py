from datetime import datetime, timezone
from uuid import uuid4

from src.domain.exceptions import UserAlreadyExistsException
from src.domain.models.user import User
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.domain.services.password_hasher import PasswordHasherInterface

DEFAULT_ROLE = "member"


class RegisterUserUseCase:
    def __init__(
        self,
        repository: UserRepositoryInterface,
        password_hasher: PasswordHasherInterface,
    ):
        self.repository = repository
        self.password_hasher = password_hasher

    async def execute(
        self, first_name: str, last_name: str, email: str, password: str
    ) -> User:
        existing = await self.repository.get_by_email(email)
        if existing:
            raise UserAlreadyExistsException(
                f"Ya existe una cuenta con el correo {email}"
            )

        user = User(
            id=uuid4(),
            first_name=first_name,
            last_name=last_name,
            email=email,
            password_hash=self.password_hasher.hash(password),
            role=DEFAULT_ROLE,
            created_at=datetime.now(timezone.utc),
        )
        return await self.repository.create(user)
