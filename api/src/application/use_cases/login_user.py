from src.domain.exceptions import InvalidCredentialsException
from src.domain.models.user import User
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.domain.services.password_hasher import PasswordHasherInterface


class LoginUserUseCase:
    def __init__(
        self,
        repository: UserRepositoryInterface,
        password_hasher: PasswordHasherInterface,
    ):
        self.repository = repository
        self.password_hasher = password_hasher

    async def execute(self, email: str, password: str) -> User:
        user = await self.repository.get_by_email(email)
        if not user or not self.password_hasher.verify(password, user.password_hash):
            raise InvalidCredentialsException("Correo o contraseña incorrectos")
        return user
