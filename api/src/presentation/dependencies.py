"""
FastAPI Dependency Injection providers.
This module wires Infrastructure implementations and Application Use Cases into API handlers.
"""

from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.use_cases.login_user import LoginUserUseCase
from src.application.use_cases.register_user import RegisterUserUseCase
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.domain.services.password_hasher import PasswordHasherInterface
from src.infrastructure.database.session import get_db_session
from src.infrastructure.repositories.user_repository import SqlAlchemyUserRepository
from src.infrastructure.security.bcrypt_password_hasher import BcryptPasswordHasher


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_db_session():
        yield session


def get_user_repository(
    session: AsyncSession = Depends(get_session),
) -> UserRepositoryInterface:
    return SqlAlchemyUserRepository(session)


def get_password_hasher() -> PasswordHasherInterface:
    return BcryptPasswordHasher()


def get_register_use_case(
    repository: UserRepositoryInterface = Depends(get_user_repository),
    password_hasher: PasswordHasherInterface = Depends(get_password_hasher),
) -> RegisterUserUseCase:
    return RegisterUserUseCase(repository, password_hasher)


def get_login_use_case(
    repository: UserRepositoryInterface = Depends(get_user_repository),
    password_hasher: PasswordHasherInterface = Depends(get_password_hasher),
) -> LoginUserUseCase:
    return LoginUserUseCase(repository, password_hasher)
