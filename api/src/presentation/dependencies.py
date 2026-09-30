"""
FastAPI Dependency Injection providers.
This module wires Infrastructure implementations and Application Use Cases into API handlers.
"""

from collections.abc import AsyncGenerator

import jwt
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.use_cases.add_team_member import AddTeamMemberUseCase
from src.application.use_cases.build_project_corpus import BuildProjectCorpusUseCase
from src.application.use_cases.create_agent_config import CreateAgentConfigUseCase
from src.application.use_cases.create_project import CreateProjectUseCase
from src.application.use_cases.create_team import CreateTeamUseCase
from src.application.use_cases.get_team_detail import GetTeamDetailUseCase
from src.application.use_cases.list_agent_configs import ListAgentConfigsUseCase
from src.application.use_cases.list_my_projects import ListMyProjectsUseCase
from src.application.use_cases.list_my_teams import ListMyTeamsUseCase
from src.application.use_cases.list_project_sources import ListProjectSourcesUseCase
from src.application.use_cases.login_user import LoginUserUseCase
from src.application.use_cases.register_user import RegisterUserUseCase
from src.application.use_cases.search_user_by_email import SearchUserByEmailUseCase
from src.application.use_cases.upload_source import UploadSourceUseCase
from src.domain.models.user import User
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.source_repository import SourceRepositoryInterface
from src.domain.repositories.team_member_repository import (
    TeamMemberRepositoryInterface,
)
from src.domain.repositories.team_project_repository import (
    TeamProjectRepositoryInterface,
)
from src.domain.repositories.team_repository import TeamRepositoryInterface
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.domain.services.encryption import EncryptionServiceInterface
from src.domain.services.file_storage import FileStorageInterface
from src.domain.services.password_hasher import PasswordHasherInterface
from src.domain.services.text_extraction import TextExtractionServiceInterface
from src.domain.services.transcription import TranscriptionServiceInterface
from src.infrastructure.ai.document_text_extractor import DocumentTextExtractor
from src.infrastructure.ai.local_whisper_transcription import (
    LocalWhisperTranscriptionService,
)
from src.infrastructure.config import settings
from src.infrastructure.database.session import get_db_session
from src.infrastructure.repositories.agent_config_repository import (
    SqlAlchemyAgentConfigRepository,
)
from src.infrastructure.repositories.project_member_repository import (
    SqlAlchemyProjectMemberRepository,
)
from src.infrastructure.repositories.project_repository import (
    SqlAlchemyProjectRepository,
)
from src.infrastructure.repositories.source_repository import SqlAlchemySourceRepository
from src.infrastructure.repositories.team_member_repository import (
    SqlAlchemyTeamMemberRepository,
)
from src.infrastructure.repositories.team_project_repository import (
    SqlAlchemyTeamProjectRepository,
)
from src.infrastructure.repositories.team_repository import SqlAlchemyTeamRepository
from src.infrastructure.repositories.user_repository import SqlAlchemyUserRepository
from src.infrastructure.security.bcrypt_password_hasher import BcryptPasswordHasher
from src.infrastructure.security.fernet_encryption import FernetEncryptionService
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


def get_text_extraction_service() -> TextExtractionServiceInterface:
    return DocumentTextExtractor()


def get_transcription_service() -> TranscriptionServiceInterface:
    return LocalWhisperTranscriptionService(model_size=settings.whisper_model_size)


def get_team_repository(
    session: AsyncSession = Depends(get_session),
) -> TeamRepositoryInterface:
    return SqlAlchemyTeamRepository(session)


def get_team_member_repository(
    session: AsyncSession = Depends(get_session),
) -> TeamMemberRepositoryInterface:
    return SqlAlchemyTeamMemberRepository(session)


def get_team_project_repository(
    session: AsyncSession = Depends(get_session),
) -> TeamProjectRepositoryInterface:
    return SqlAlchemyTeamProjectRepository(session)


def get_agent_config_repository(
    session: AsyncSession = Depends(get_session),
) -> AgentConfigRepositoryInterface:
    return SqlAlchemyAgentConfigRepository(session)


def get_encryption_service() -> EncryptionServiceInterface:
    return FernetEncryptionService()


def get_create_project_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    member_repository: ProjectMemberRepositoryInterface = Depends(
        get_project_member_repository
    ),
    team_repository: TeamRepositoryInterface = Depends(get_team_repository),
    team_member_repository: TeamMemberRepositoryInterface = Depends(
        get_team_member_repository
    ),
    team_project_repository: TeamProjectRepositoryInterface = Depends(
        get_team_project_repository
    ),
) -> CreateProjectUseCase:
    return CreateProjectUseCase(
        project_repository,
        member_repository,
        team_repository,
        team_member_repository,
        team_project_repository,
    )


def get_list_my_projects_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
) -> ListMyProjectsUseCase:
    return ListMyProjectsUseCase(project_repository)


def get_create_team_use_case(
    team_repository: TeamRepositoryInterface = Depends(get_team_repository),
    member_repository: TeamMemberRepositoryInterface = Depends(
        get_team_member_repository
    ),
) -> CreateTeamUseCase:
    return CreateTeamUseCase(team_repository, member_repository)


def get_add_team_member_use_case(
    team_repository: TeamRepositoryInterface = Depends(get_team_repository),
    member_repository: TeamMemberRepositoryInterface = Depends(
        get_team_member_repository
    ),
    user_repository: UserRepositoryInterface = Depends(get_user_repository),
) -> AddTeamMemberUseCase:
    return AddTeamMemberUseCase(team_repository, member_repository, user_repository)


def get_list_my_teams_use_case(
    team_repository: TeamRepositoryInterface = Depends(get_team_repository),
) -> ListMyTeamsUseCase:
    return ListMyTeamsUseCase(team_repository)


def get_team_detail_use_case(
    team_repository: TeamRepositoryInterface = Depends(get_team_repository),
    member_repository: TeamMemberRepositoryInterface = Depends(
        get_team_member_repository
    ),
    user_repository: UserRepositoryInterface = Depends(get_user_repository),
) -> GetTeamDetailUseCase:
    return GetTeamDetailUseCase(team_repository, member_repository, user_repository)


def get_search_user_by_email_use_case(
    user_repository: UserRepositoryInterface = Depends(get_user_repository),
) -> SearchUserByEmailUseCase:
    return SearchUserByEmailUseCase(user_repository)


def get_create_agent_config_use_case(
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
    encryption_service: EncryptionServiceInterface = Depends(get_encryption_service),
) -> CreateAgentConfigUseCase:
    return CreateAgentConfigUseCase(agent_config_repository, encryption_service)


def get_list_agent_configs_use_case(
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
) -> ListAgentConfigsUseCase:
    return ListAgentConfigsUseCase(agent_config_repository)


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


def get_build_project_corpus_use_case(
    source_repository: SourceRepositoryInterface = Depends(get_source_repository),
    file_storage: FileStorageInterface = Depends(get_file_storage),
    text_extractor: TextExtractionServiceInterface = Depends(get_text_extraction_service),
    transcription_service: TranscriptionServiceInterface = Depends(
        get_transcription_service
    ),
) -> BuildProjectCorpusUseCase:
    return BuildProjectCorpusUseCase(
        source_repository, file_storage, text_extractor, transcription_service
    )
