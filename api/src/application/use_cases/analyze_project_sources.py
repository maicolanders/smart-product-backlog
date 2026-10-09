from uuid import UUID, uuid4

from src.application.use_cases.build_project_corpus import BuildProjectCorpusUseCase
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.epic import Epic
from src.domain.models.pipeline_stage import PENDING_VALIDATION, STAGE_GENERACION_HU
from src.domain.models.pipeline_run import IN_PROGRESS as RUN_IN_PROGRESS
from src.domain.models.pipeline_run import PENDING as RUN_PENDING
from src.domain.models.source import PROCESSED
from src.domain.models.user_story import DRAFT, UserStory
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.source_repository import SourceRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.agent_client import AgentCallParams, AgentClientFactoryInterface
from src.domain.services.encryption import EncryptionServiceInterface


class AnalyzeProjectSourcesUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        agent_config_repository: AgentConfigRepositoryInterface,
        encryption_service: EncryptionServiceInterface,
        build_corpus_use_case: BuildProjectCorpusUseCase,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        source_repository: SourceRepositoryInterface,
        pipeline_repository: PipelineRepositoryInterface,
        agent_client_factory: AgentClientFactoryInterface,
    ):
        self.project_repository = project_repository
        self.agent_config_repository = agent_config_repository
        self.encryption_service = encryption_service
        self.build_corpus_use_case = build_corpus_use_case
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.source_repository = source_repository
        self.pipeline_repository = pipeline_repository
        self.agent_client_factory = agent_client_factory

    async def execute(
        self, project_id: UUID, user_id: UUID, source_ids: list[UUID]
    ) -> list[tuple[Epic, list[UserStory]]]:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        configs = await self.agent_config_repository.list_by_user(str(user_id))
        active_configs = [c for c in configs if c.is_active]
        if not active_configs:
            raise BusinessRuleViolationException(
                "No tienes ningún agente de IA configurado. Configura uno en "
                "Configuración → Agentes de IA antes de analizar este proyecto."
            )
        config = active_configs[0]  # list_by_user ya ordena por created_at desc

        api_key = (
            self.encryption_service.decrypt(config.api_key_encrypted)
            if config.api_key_encrypted
            else None
        )

        corpus = await self.build_corpus_use_case.execute(project_id, source_ids)
        if not corpus.combined_text.strip():
            raise BusinessRuleViolationException(
                "No se pudo extraer contenido analizable de las fuentes seleccionadas."
            )

        client = self.agent_client_factory.get_client(config.provider)
        params = AgentCallParams(
            provider=config.provider,
            model_name=config.model_name,
            api_key=api_key,
            base_url=config.base_url,
        )
        epic_drafts = await client.generate_backlog_draft(corpus.combined_text, params)

        created: list[tuple[Epic, list[UserStory]]] = []
        for draft in epic_drafts:
            epic = await self.epic_repository.create(
                Epic(
                    id=uuid4(),
                    project_id=project_id,
                    title=draft.title,
                    description=draft.description,
                )
            )
            stories: list[UserStory] = []
            for story_draft in draft.stories:
                story = await self.user_story_repository.create(
                    UserStory(
                        id=uuid4(),
                        epic_id=epic.id,
                        role=story_draft.role,
                        need=story_draft.need,
                        benefit=story_draft.benefit,
                        acceptance_criteria=story_draft.acceptance_criteria,
                        story_type=None,
                        status=DRAFT,
                    )
                )
                stories.append(story)
            created.append((epic, stories))

        for source_id in source_ids:
            await self.source_repository.update_status(str(source_id), PROCESSED)

        await self._advance_pipeline(project_id)

        return created

    async def _advance_pipeline(self, project_id: UUID) -> None:
        run = await self.pipeline_repository.get_or_create_run(str(project_id))
        stage = await self.pipeline_repository.get_or_create_stage(
            str(run.id), STAGE_GENERACION_HU
        )
        stage.status = PENDING_VALIDATION
        await self.pipeline_repository.update_stage(stage)

        if run.status == RUN_PENDING:
            run.status = RUN_IN_PROGRESS
            await self.pipeline_repository.update_run(run)
