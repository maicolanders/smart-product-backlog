"""
FastAPI Dependency Injection providers.
This module wires Infrastructure implementations and Application Use Cases into API handlers.
"""

from collections.abc import AsyncGenerator

import jwt
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.use_cases.create_project import CreateProjectUseCase
from src.application.use_cases.list_project_sources import ListProjectSourcesUseCase
from src.application.use_cases.login_user import LoginUserUseCase
from src.application.use_cases.register_user import RegisterUserUseCase
from src.application.use_cases.upload_source import UploadSourceUseCase
from src.domain.models.user import User
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.source_repository import SourceRepositoryInterface
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.domain.services.file_storage import FileStorageInterface
from src.domain.services.password_hasher import PasswordHasherInterface
from src.infrastructure.database.session import get_db_session
from src.infrastructure.repositories.project_member_repository import (
    SqlAlchemyProjectMemberRepository,
)
from src.infrastructure.repositories.project_repository import (
    SqlAlchemyProjectRepository,
)
from src.infrastructure.repositories.source_repository import SqlAlchemySourceRepository
from src.infrastructure.repositories.user_repository import SqlAlchemyUserRepository
from src.infrastructure.security.bcrypt_password_hasher import BcryptPasswordHasher
from src.infrastructure.security.jwt_service import decode_access_token
from src.infrastructure.storage.local_file_storage import LocalFileStorage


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


def get_project_repository(
    session: AsyncSession = Depends(get_session),
) -> ProjectRepositoryInterface:
    return SqlAlchemyProjectRepository(session)


def get_project_member_repository(
    session: AsyncSession = Depends(get_session),
) -> ProjectMemberRepositoryInterface:
    return SqlAlchemyProjectMemberRepository(session)


def get_source_repository(
    session: AsyncSession = Depends(get_session),
) -> SourceRepositoryInterface:
    return SqlAlchemySourceRepository(session)


def get_file_storage() -> FileStorageInterface:
    return LocalFileStorage()


def get_create_project_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    member_repository: ProjectMemberRepositoryInterface = Depends(
        get_project_member_repository
    ),
) -> CreateProjectUseCase:
    return CreateProjectUseCase(project_repository, member_repository)


def get_upload_source_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    source_repository: SourceRepositoryInterface = Depends(get_source_repository),
    member_repository: ProjectMemberRepositoryInterface = Depends(
        get_project_member_repository
    ),
    file_storage: FileStorageInterface = Depends(get_file_storage),
) -> UploadSourceUseCase:
    return UploadSourceUseCase(
        project_repository, source_repository, member_repository, file_storage
    )


def get_list_project_sources_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    source_repository: SourceRepositoryInterface = Depends(get_source_repository),
) -> ListProjectSourcesUseCase:
    return ListProjectSourcesUseCase(project_repository, source_repository)
