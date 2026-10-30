from uuid import UUID

from src.application.use_cases.estimation_support import (
    build_estimation,
    project_context,
    resolve_agent_params,
)
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.estimation import Estimation, EstimationQuestion
from src.domain.models.pipeline_stage import PENDING_VALIDATION, STAGE_ESTIMACION
from src.domain.models.user_story import CLASSIFIED
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.agent_client import AgentClientFactoryInterface, StoryToEstimate
from src.domain.services.encryption import EncryptionServiceInterface


class EstimateProjectStoriesUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        pipeline_repository: PipelineRepositoryInterface,
        agent_config_repository: AgentConfigRepositoryInterface,
        encryption_service: EncryptionServiceInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        estimation_repository: EstimationRepositoryInterface,
        agent_client_factory: AgentClientFactoryInterface,
    ):
        self.project_repository = project_repository
        self.pipeline_repository = pipeline_repository
        self.agent_config_repository = agent_config_repository
        self.encryption_service = encryption_service
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.estimation_repository = estimation_repository
        self.agent_client_factory = agent_client_factory

    async def execute(self, project_id: UUID, user_id: UUID) -> list[Estimation]:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        run = await self.pipeline_repository.get_or_create_run(str(project_id))
        if run.current_stage < STAGE_ESTIMACION:
            raise BusinessRuleViolationException(
                "Primero debes aprobar la etapa 2 (Clasificación) antes de estimar."
            )

        epics = await self.epic_repository.list_by_project(str(project_id))
        epic_titles = {epic.id: epic.title for epic in epics}
        stories = await self.user_story_repository.list_by_epic_ids(
            [str(epic.id) for epic in epics]
        )
        existing = await self.estimation_repository.get_by_story_ids(
            [str(story.id) for story in stories]
        )
        pending = [
            s for s in stories if s.status == CLASSIFIED and str(s.id) not in existing
        ]
        if not pending:
            raise BusinessRuleViolationException(
                "No hay historias pendientes de estimar en este proyecto."
            )

        params = await resolve_agent_params(
            user_id, self.agent_config_repository, self.encryption_service
        )
        client = self.agent_client_factory.get_client(params.provider)
        results = await client.estimate_user_stories(
            [
                StoryToEstimate(
                    id=str(s.id),
                    story_type=s.story_type,
                    epic_title=epic_titles.get(s.epic_id, ""),
                    role=s.role,
                    need=s.need,
                    benefit=s.benefit,
                    acceptance_criteria=s.acceptance_criteria,
                )
                for s in pending
            ],
            project_context(project),
            params,
        )
        results_by_story_id = {result.story_id: result for result in results}

        saved: list[Estimation] = []
        for story in pending:
            result = results_by_story_id.get(str(story.id))
            if not result:
                continue
            saved.append(
                await self.estimation_repository.upsert(
                    build_estimation(
                        story.id,
                        story.story_type,
                        result.factors,
                        [EstimationQuestion(question=q) for q in result.questions],
                        result.confidence,
                        adjusted_by_user=False,
                    )
                )
            )

        stage = await self.pipeline_repository.get_or_create_stage(
            str(run.id), STAGE_ESTIMACION
        )
        stage.status = PENDING_VALIDATION
        await self.pipeline_repository.update_stage(stage)

        return saved
