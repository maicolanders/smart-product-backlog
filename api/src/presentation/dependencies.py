"""
FastAPI Dependency Injection providers.
This module wires Infrastructure implementations and Application Use Cases into API handlers.
"""

from collections.abc import AsyncGenerator

import jwt
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.use_cases.login_user import LoginUserUseCase
from src.application.use_cases.register_user import RegisterUserUseCase
from src.domain.models.user import User
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.domain.services.password_hasher import PasswordHasherInterface
from src.infrastructure.database.session import get_db_session
from src.infrastructure.repositories.user_repository import SqlAlchemyUserRepository
from src.infrastructure.security.bcrypt_password_hasher import BcryptPasswordHasher
from src.infrastructure.security.jwt_service import decode_access_token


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


async def get_current_user(
    authorization: str = Header(default=""),
    repository: UserRepositoryInterface = Depends(get_user_repository),
) -> User:
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="No autenticado"
        )

    token = authorization.removeprefix("Bearer ").strip()
    try:
        payload = decode_access_token(token)
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión inválida o expirada",
        ) from exc

    user = await repository.get_by_id(payload.get("sub", ""))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no encontrado"
        )
    return user
