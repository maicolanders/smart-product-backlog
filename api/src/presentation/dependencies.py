"""
FastAPI Dependency Injection providers.
This module wires Infrastructure implementations and Application Use Cases into API handlers.
"""

from collections.abc import AsyncGenerator

import jwt
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.use_cases.add_team_member import AddTeamMemberUseCase
from src.application.use_cases.answer_estimation_questions import (
    AnswerEstimationQuestionsUseCase,
)
from src.application.use_cases.answer_prioritization_questions import (
    AnswerPrioritizationQuestionsUseCase,
)
from src.application.use_cases.analyze_project_sources import (
    AnalyzeProjectSourcesUseCase,
)
from src.application.use_cases.build_project_corpus import BuildProjectCorpusUseCase
from src.application.use_cases.classify_project_stories import (
    ClassifyProjectStoriesUseCase,
)
from src.application.use_cases.create_agent_config import CreateAgentConfigUseCase
from src.application.use_cases.create_project import CreateProjectUseCase
from src.application.use_cases.create_team import CreateTeamUseCase
from src.application.use_cases.delete_epic import DeleteEpicUseCase
from src.application.use_cases.delete_user_story import DeleteUserStoryUseCase
from src.application.use_cases.estimate_project_stories import (
    EstimateProjectStoriesUseCase,
)
from src.application.use_cases.get_final_backlog import GetFinalBacklogUseCase
from src.application.use_cases.generate_technical_spec import GenerateTechnicalSpecUseCase
from src.application.use_cases.get_dashboard import GetDashboardUseCase
from src.application.use_cases.get_project_report import GetProjectReportUseCase
from src.application.use_cases.get_technical_spec import GetTechnicalSpecUseCase
from src.application.use_cases.get_classification_review import (
    GetClassificationReviewUseCase,
)
from src.application.use_cases.get_estimation_review import GetEstimationReviewUseCase
from src.application.use_cases.get_pipeline_status import GetPipelineStatusUseCase
from src.application.use_cases.get_prioritization_review import (
    GetPrioritizationReviewUseCase,
)
from src.application.use_cases.get_project_backlog import GetProjectBacklogUseCase
from src.application.use_cases.get_smart_backlog import GetSmartBacklogUseCase
from src.application.use_cases.get_team_detail import GetTeamDetailUseCase
from src.application.use_cases.list_agent_configs import ListAgentConfigsUseCase
from src.application.use_cases.manage_agent_config import (
    DeleteAgentConfigUseCase,
    SetAgentConfigActiveUseCase,
)
from src.application.use_cases.list_my_projects import ListMyProjectsUseCase
from src.application.use_cases.list_my_teams import ListMyTeamsUseCase
from src.application.use_cases.list_project_members import ListProjectMembersUseCase
from src.application.use_cases.list_project_sources import ListProjectSourcesUseCase
from src.application.use_cases.list_validation_history import ListValidationHistoryUseCase
from src.application.use_cases.login_user import LoginUserUseCase
from src.application.use_cases.move_story_priority import MoveStoryPriorityUseCase
from src.application.use_cases.prioritize_project_stories import (
    PrioritizeProjectStoriesUseCase,
)
from src.application.use_cases.register_user import RegisterUserUseCase
from src.application.use_cases.search_user_by_email import SearchUserByEmailUseCase
from src.application.use_cases.set_prioritization_method import (
    SetPrioritizationMethodUseCase,
)
from src.application.use_cases.update_epic import UpdateEpicUseCase
from src.application.use_cases.update_story_classification import (
    UpdateStoryClassificationUseCase,
)
from src.application.use_cases.update_story_estimation import (
    UpdateStoryEstimationUseCase,
)
from src.application.use_cases.update_story_prioritization import (
    UpdateStoryPrioritizationUseCase,
)
from src.application.use_cases.update_user_story import UpdateUserStoryUseCase
from src.application.use_cases.upload_source import UploadSourceUseCase
from src.application.use_cases.validate_pipeline_stage import (
    ValidatePipelineStageUseCase,
)
from src.domain.models.user import User
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.classification_repository import (
    ClassificationRepositoryInterface,
)
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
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
from src.domain.repositories.technical_spec_repository import (
    TechnicalSpecRepositoryInterface,
)
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.agent_client import AgentClientFactoryInterface
from src.domain.services.encryption import EncryptionServiceInterface
from src.domain.services.file_storage import FileStorageInterface
from src.domain.services.password_hasher import PasswordHasherInterface
from src.domain.services.text_extraction import TextExtractionServiceInterface
from src.domain.services.transcription import TranscriptionServiceInterface
from src.infrastructure.ai.agent_client_factory import AgentClientFactory
from src.infrastructure.ai.document_text_extractor import DocumentTextExtractor
from src.infrastructure.ai.local_whisper_transcription import (
    LocalWhisperTranscriptionService,
)
from src.infrastructure.config import settings
from src.infrastructure.database.session import get_db_session
from src.infrastructure.repositories.agent_config_repository import (
    SqlAlchemyAgentConfigRepository,
)
from src.infrastructure.repositories.classification_repository import (
    SqlAlchemyClassificationRepository,
)
from src.infrastructure.repositories.epic_repository import SqlAlchemyEpicRepository
from src.infrastructure.repositories.estimation_repository import (
    SqlAlchemyEstimationRepository,
)
from src.infrastructure.repositories.pipeline_repository import (
    SqlAlchemyPipelineRepository,
)
from src.infrastructure.repositories.prioritization_repository import (
    SqlAlchemyPrioritizationRepository,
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
from src.infrastructure.repositories.technical_spec_repository import (
    SqlAlchemyTechnicalSpecRepository,
)
from src.infrastructure.repositories.user_repository import SqlAlchemyUserRepository
from src.infrastructure.repositories.user_story_repository import (
    SqlAlchemyUserStoryRepository,
)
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


def get_epic_repository(
    session: AsyncSession = Depends(get_session),
) -> EpicRepositoryInterface:
    return SqlAlchemyEpicRepository(session)


def get_user_story_repository(
    session: AsyncSession = Depends(get_session),
) -> UserStoryRepositoryInterface:
    return SqlAlchemyUserStoryRepository(session)


def get_pipeline_repository(
    session: AsyncSession = Depends(get_session),
) -> PipelineRepositoryInterface:
    return SqlAlchemyPipelineRepository(session)


def get_classification_repository(
    session: AsyncSession = Depends(get_session),
) -> ClassificationRepositoryInterface:
    return SqlAlchemyClassificationRepository(session)


def get_estimation_repository(
    session: AsyncSession = Depends(get_session),
) -> EstimationRepositoryInterface:
    return SqlAlchemyEstimationRepository(session)


def get_prioritization_repository(
    session: AsyncSession = Depends(get_session),
) -> PrioritizationRepositoryInterface:
    return SqlAlchemyPrioritizationRepository(session)


def get_agent_client_factory() -> AgentClientFactoryInterface:
    return AgentClientFactory()


def get_analyze_project_sources_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
    encryption_service: EncryptionServiceInterface = Depends(get_encryption_service),
    build_corpus_use_case: BuildProjectCorpusUseCase = Depends(
        get_build_project_corpus_use_case
    ),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    source_repository: SourceRepositoryInterface = Depends(get_source_repository),
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
    agent_client_factory: AgentClientFactoryInterface = Depends(get_agent_client_factory),
) -> AnalyzeProjectSourcesUseCase:
    return AnalyzeProjectSourcesUseCase(
        project_repository,
        agent_config_repository,
        encryption_service,
        build_corpus_use_case,
        epic_repository,
        user_story_repository,
        source_repository,
        pipeline_repository,
        agent_client_factory,
    )


def get_get_project_backlog_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
) -> GetProjectBacklogUseCase:
    return GetProjectBacklogUseCase(
        project_repository, epic_repository, user_story_repository
    )


def get_update_epic_use_case(
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
) -> UpdateEpicUseCase:
    return UpdateEpicUseCase(epic_repository)


def get_delete_epic_use_case(
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
) -> DeleteEpicUseCase:
    return DeleteEpicUseCase(epic_repository)


def get_update_user_story_use_case(
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
) -> UpdateUserStoryUseCase:
    return UpdateUserStoryUseCase(user_story_repository)


def get_delete_user_story_use_case(
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
) -> DeleteUserStoryUseCase:
    return DeleteUserStoryUseCase(user_story_repository)


def get_get_pipeline_status_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
) -> GetPipelineStatusUseCase:
    return GetPipelineStatusUseCase(project_repository, pipeline_repository)


def get_validate_pipeline_stage_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
    prioritization_repository: PrioritizationRepositoryInterface = Depends(
        get_prioritization_repository
    ),
) -> ValidatePipelineStageUseCase:
    return ValidatePipelineStageUseCase(
        project_repository,
        pipeline_repository,
        epic_repository,
        user_story_repository,
        estimation_repository,
        prioritization_repository,
    )


def get_classify_project_stories_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
    encryption_service: EncryptionServiceInterface = Depends(get_encryption_service),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    classification_repository: ClassificationRepositoryInterface = Depends(
        get_classification_repository
    ),
    agent_client_factory: AgentClientFactoryInterface = Depends(get_agent_client_factory),
) -> ClassifyProjectStoriesUseCase:
    return ClassifyProjectStoriesUseCase(
        project_repository,
        pipeline_repository,
        agent_config_repository,
        encryption_service,
        epic_repository,
        user_story_repository,
        classification_repository,
        agent_client_factory,
    )


def get_get_classification_review_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    classification_repository: ClassificationRepositoryInterface = Depends(
        get_classification_repository
    ),
) -> GetClassificationReviewUseCase:
    return GetClassificationReviewUseCase(
        project_repository, epic_repository, user_story_repository, classification_repository
    )


def get_update_story_classification_use_case(
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    classification_repository: ClassificationRepositoryInterface = Depends(
        get_classification_repository
    ),
    project_member_repository: ProjectMemberRepositoryInterface = Depends(
        get_project_member_repository
    ),
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
) -> UpdateStoryClassificationUseCase:
    return UpdateStoryClassificationUseCase(
        user_story_repository,
        classification_repository,
        project_member_repository,
        agent_config_repository,
    )


def get_list_project_members_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    member_repository: ProjectMemberRepositoryInterface = Depends(
        get_project_member_repository
    ),
    user_repository: UserRepositoryInterface = Depends(get_user_repository),
) -> ListProjectMembersUseCase:
    return ListProjectMembersUseCase(project_repository, member_repository, user_repository)


def get_estimate_project_stories_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
    encryption_service: EncryptionServiceInterface = Depends(get_encryption_service),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
    agent_client_factory: AgentClientFactoryInterface = Depends(get_agent_client_factory),
) -> EstimateProjectStoriesUseCase:
    return EstimateProjectStoriesUseCase(
        project_repository,
        pipeline_repository,
        agent_config_repository,
        encryption_service,
        epic_repository,
        user_story_repository,
        estimation_repository,
        agent_client_factory,
    )


def get_get_estimation_review_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
) -> GetEstimationReviewUseCase:
    return GetEstimationReviewUseCase(
        project_repository, epic_repository, user_story_repository, estimation_repository
    )


def get_update_story_estimation_use_case(
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
) -> UpdateStoryEstimationUseCase:
    return UpdateStoryEstimationUseCase(
        user_story_repository, epic_repository, estimation_repository
    )


def get_answer_estimation_questions_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
    encryption_service: EncryptionServiceInterface = Depends(get_encryption_service),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
    agent_client_factory: AgentClientFactoryInterface = Depends(get_agent_client_factory),
) -> AnswerEstimationQuestionsUseCase:
    return AnswerEstimationQuestionsUseCase(
        project_repository,
        agent_config_repository,
        encryption_service,
        epic_repository,
        user_story_repository,
        estimation_repository,
        agent_client_factory,
    )


def get_prioritize_project_stories_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
    encryption_service: EncryptionServiceInterface = Depends(get_encryption_service),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
    prioritization_repository: PrioritizationRepositoryInterface = Depends(
        get_prioritization_repository
    ),
    agent_client_factory: AgentClientFactoryInterface = Depends(get_agent_client_factory),
) -> PrioritizeProjectStoriesUseCase:
    return PrioritizeProjectStoriesUseCase(
        project_repository,
        pipeline_repository,
        agent_config_repository,
        encryption_service,
        epic_repository,
        user_story_repository,
        estimation_repository,
        prioritization_repository,
        agent_client_factory,
    )


def get_get_prioritization_review_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
    prioritization_repository: PrioritizationRepositoryInterface = Depends(
        get_prioritization_repository
    ),
) -> GetPrioritizationReviewUseCase:
    return GetPrioritizationReviewUseCase(
        project_repository,
        epic_repository,
        user_story_repository,
        estimation_repository,
        prioritization_repository,
    )


def get_set_prioritization_method_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
    prioritization_repository: PrioritizationRepositoryInterface = Depends(
        get_prioritization_repository
    ),
) -> SetPrioritizationMethodUseCase:
    return SetPrioritizationMethodUseCase(
        project_repository,
        pipeline_repository,
        epic_repository,
        user_story_repository,
        estimation_repository,
        prioritization_repository,
    )


def get_update_story_prioritization_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
    prioritization_repository: PrioritizationRepositoryInterface = Depends(
        get_prioritization_repository
    ),
) -> UpdateStoryPrioritizationUseCase:
    return UpdateStoryPrioritizationUseCase(
        project_repository,
        epic_repository,
        user_story_repository,
        estimation_repository,
        prioritization_repository,
    )


def get_answer_prioritization_questions_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
    encryption_service: EncryptionServiceInterface = Depends(get_encryption_service),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
    prioritization_repository: PrioritizationRepositoryInterface = Depends(
        get_prioritization_repository
    ),
    agent_client_factory: AgentClientFactoryInterface = Depends(get_agent_client_factory),
) -> AnswerPrioritizationQuestionsUseCase:
    return AnswerPrioritizationQuestionsUseCase(
        project_repository,
        agent_config_repository,
        encryption_service,
        epic_repository,
        user_story_repository,
        estimation_repository,
        prioritization_repository,
        agent_client_factory,
    )


def get_move_story_priority_use_case(
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    prioritization_repository: PrioritizationRepositoryInterface = Depends(
        get_prioritization_repository
    ),
) -> MoveStoryPriorityUseCase:
    return MoveStoryPriorityUseCase(
        epic_repository, user_story_repository, prioritization_repository
    )


def get_get_smart_backlog_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
    epic_repository: EpicRepositoryInterface = Depends(get_epic_repository),
    user_story_repository: UserStoryRepositoryInterface = Depends(
        get_user_story_repository
    ),
    estimation_repository: EstimationRepositoryInterface = Depends(
        get_estimation_repository
    ),
    prioritization_repository: PrioritizationRepositoryInterface = Depends(
        get_prioritization_repository
    ),
) -> GetSmartBacklogUseCase:
    return GetSmartBacklogUseCase(
        project_repository,
        pipeline_repository,
        epic_repository,
        user_story_repository,
        estimation_repository,
        prioritization_repository,
    )


def get_get_final_backlog_use_case(
    get_smart_backlog: GetSmartBacklogUseCase = Depends(get_get_smart_backlog_use_case),
) -> GetFinalBacklogUseCase:
    return GetFinalBacklogUseCase(get_smart_backlog)


def get_list_validation_history_use_case(
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
) -> ListValidationHistoryUseCase:
    return ListValidationHistoryUseCase(pipeline_repository)


def get_technical_spec_repository(
    session: AsyncSession = Depends(get_session),
) -> TechnicalSpecRepositoryInterface:
    return SqlAlchemyTechnicalSpecRepository(session)


def get_generate_technical_spec_use_case(
    get_final_backlog: GetFinalBacklogUseCase = Depends(get_get_final_backlog_use_case),
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
    encryption_service: EncryptionServiceInterface = Depends(get_encryption_service),
    technical_spec_repository: TechnicalSpecRepositoryInterface = Depends(
        get_technical_spec_repository
    ),
    agent_client_factory: AgentClientFactoryInterface = Depends(get_agent_client_factory),
) -> GenerateTechnicalSpecUseCase:
    return GenerateTechnicalSpecUseCase(
        get_final_backlog,
        agent_config_repository,
        encryption_service,
        technical_spec_repository,
        agent_client_factory,
    )


def get_get_technical_spec_use_case(
    get_final_backlog: GetFinalBacklogUseCase = Depends(get_get_final_backlog_use_case),
    technical_spec_repository: TechnicalSpecRepositoryInterface = Depends(
        get_technical_spec_repository
    ),
) -> GetTechnicalSpecUseCase:
    return GetTechnicalSpecUseCase(get_final_backlog, technical_spec_repository)


def get_get_project_report_use_case(
    get_final_backlog: GetFinalBacklogUseCase = Depends(get_get_final_backlog_use_case),
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
) -> GetProjectReportUseCase:
    return GetProjectReportUseCase(get_final_backlog, pipeline_repository)


def get_get_dashboard_use_case(
    project_repository: ProjectRepositoryInterface = Depends(get_project_repository),
    pipeline_repository: PipelineRepositoryInterface = Depends(get_pipeline_repository),
) -> GetDashboardUseCase:
    return GetDashboardUseCase(project_repository, pipeline_repository)


def get_set_agent_config_active_use_case(
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
) -> SetAgentConfigActiveUseCase:
    return SetAgentConfigActiveUseCase(agent_config_repository)


def get_delete_agent_config_use_case(
    agent_config_repository: AgentConfigRepositoryInterface = Depends(
        get_agent_config_repository
    ),
) -> DeleteAgentConfigUseCase:
    return DeleteAgentConfigUseCase(agent_config_repository)
