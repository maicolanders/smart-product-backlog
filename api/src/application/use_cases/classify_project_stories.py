from uuid import UUID, uuid4

from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.classification import Classification
from src.domain.models.pipeline_stage import (
    PENDING_VALIDATION,
    STAGE_CLASIFICACION,
)
from src.domain.models.user_story import DRAFT, TYPE_IA, UserStory
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.classification_repository import (
    ClassificationRepositoryInterface,
)
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.agent_client import (
    AgentCallParams,
    AgentClientFactoryInterface,
    StoryToClassify,
)
from src.domain.services.encryption import EncryptionServiceInterface


class ClassifyProjectStoriesUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        pipeline_repository: PipelineRepositoryInterface,
        agent_config_repository: AgentConfigRepositoryInterface,
        encryption_service: EncryptionServiceInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        classification_repository: ClassificationRepositoryInterface,
        agent_client_factory: AgentClientFactoryInterface,
    ):
        self.project_repository = project_repository
        self.pipeline_repository = pipeline_repository
        self.agent_config_repository = agent_config_repository
        self.encryption_service = encryption_service
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.classification_repository = classification_repository
        self.agent_client_factory = agent_client_factory

    async def execute(self, project_id: UUID, user_id: UUID) -> list[UserStory]:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        run = await self.pipeline_repository.get_or_create_run(str(project_id))
        if run.current_stage < STAGE_CLASIFICACION:
            raise BusinessRuleViolationException(
                "Primero debes aprobar la etapa 1 (Generación de HU) antes de clasificar."
            )

        epics = await self.epic_repository.list_by_project(str(project_id))
        all_stories = await self.user_story_repository.list_by_epic_ids(
            [str(epic.id) for epic in epics]
        )
        draft_stories = [story for story in all_stories if story.status == DRAFT]
        if not draft_stories:
            raise BusinessRuleViolationException(
                "No hay historias pendientes de clasificar en este proyecto."
            )

        configs = await self.agent_config_repository.list_by_user(str(user_id))
        active_configs = [c for c in configs if c.is_active]
        if not active_configs:
            raise BusinessRuleViolationException(
                "No tienes ningún agente de IA configurado. Configura uno en "
                "Configuración → Agentes de IA antes de clasificar."
            )
        config = active_configs[0]
        api_key = (
            self.encryption_service.decrypt(config.api_key_encrypted)
            if config.api_key_encrypted
            else None
        )

        client = self.agent_client_factory.get_client(config.provider)
        params = AgentCallParams(
            provider=config.provider,
            model_name=config.model_name,
            api_key=api_key,
            base_url=config.base_url,
        )
        stories_to_classify = [
            StoryToClassify(id=str(s.id), role=s.role, need=s.need, benefit=s.benefit)
            for s in draft_stories
        ]
        results = await client.classify_user_stories(stories_to_classify, params)
        results_by_story_id = {result.story_id: result for result in results}

        updated: list[UserStory] = []
        for story in draft_stories:
            result = results_by_story_id.get(str(story.id))
            if not result:
                continue
            await self.classification_repository.upsert(
                Classification(
                    id=uuid4(),
                    story_id=story.id,
                    type=result.type,
                    justification=result.justification,
                )
            )
            story.story_type = result.type
            # Una HU IA queda por defecto a cargo del agente; una Tradicional
            # espera a que se le asigne un miembro del proyecto.
            if result.type == TYPE_IA:
                story.agent_config_id = config.id
                story.assignee_id = None
            else:
                story.agent_config_id = None
            updated.append(await self.user_story_repository.update(story))

        stage = await self.pipeline_repository.get_or_create_stage(
            str(run.id), STAGE_CLASIFICACION
        )
        stage.status = PENDING_VALIDATION
        await self.pipeline_repository.update_stage(stage)

        return updated
