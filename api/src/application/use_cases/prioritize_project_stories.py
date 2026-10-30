from uuid import UUID, uuid4

from src.application.use_cases.estimation_support import project_context, resolve_agent_params
from src.application.use_cases.prioritization_support import (
    current_method,
    load_project_stories,
    recompute_order,
)
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.estimation import EstimationQuestion
from src.domain.models.pipeline_stage import PENDING_VALIDATION, STAGE_PRIORIZACION
from src.domain.models.prioritization import Prioritization
from src.domain.models.user_story import ESTIMATED
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.agent_client import AgentClientFactoryInterface, StoryToPrioritize
from src.domain.services.effort_calculator import job_size
from src.domain.services.encryption import EncryptionServiceInterface


class PrioritizeProjectStoriesUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        pipeline_repository: PipelineRepositoryInterface,
        agent_config_repository: AgentConfigRepositoryInterface,
        encryption_service: EncryptionServiceInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        estimation_repository: EstimationRepositoryInterface,
        prioritization_repository: PrioritizationRepositoryInterface,
        agent_client_factory: AgentClientFactoryInterface,
    ):
        self.project_repository = project_repository
        self.pipeline_repository = pipeline_repository
        self.agent_config_repository = agent_config_repository
        self.encryption_service = encryption_service
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.estimation_repository = estimation_repository
        self.prioritization_repository = prioritization_repository
        self.agent_client_factory = agent_client_factory

    async def execute(self, project_id: UUID, user_id: UUID) -> None:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        run = await self.pipeline_repository.get_or_create_run(str(project_id))
        if run.current_stage < STAGE_PRIORIZACION:
            raise BusinessRuleViolationException(
                "Primero debes aprobar la etapa 3 (Estimación) antes de priorizar."
            )

        epics_by_id, stories = await load_project_stories(
            project_id, self.epic_repository, self.user_story_repository
        )
        story_ids = [str(s.id) for s in stories]
        existing = await self.prioritization_repository.get_by_story_ids(story_ids)
        pending = [s for s in stories if s.status == ESTIMATED and str(s.id) not in existing]
        if not pending:
            raise BusinessRuleViolationException(
                "No hay historias pendientes de priorizar en este proyecto."
            )
        estimations = await self.estimation_repository.get_by_story_ids(story_ids)

        params = await resolve_agent_params(
            user_id, self.agent_config_repository, self.encryption_service
        )
        client = self.agent_client_factory.get_client(params.provider)
        stories_to_prioritize = []
        for s in pending:
            estimation = estimations.get(str(s.id))
            stories_to_prioritize.append(
                StoryToPrioritize(
                    id=str(s.id),
                    story_type=s.story_type,
                    epic_title=epics_by_id[s.epic_id].title,
                    role=s.role,
                    need=s.need,
                    benefit=s.benefit,
                    acceptance_criteria=s.acceptance_criteria,
                    story_points=(
                        job_size(estimation.effort, estimation.story_points)
                        if estimation
                        else None
                    ),
                )
            )
        results = await client.prioritize_user_stories(
            stories_to_prioritize, project_context(project), params
        )

        method = current_method(project)
        await recompute_order(
            project_id,
            method,
            self.epic_repository,
            self.user_story_repository,
            self.estimation_repository,
            self.prioritization_repository,
            changed=[
                Prioritization(
                    id=uuid4(),
                    story_id=UUID(result.story_id),
                    method=method,
                    factors=result.factors,
                    moscow=result.moscow,
                    moscow_justification=result.moscow_justification,
                    questions=[EstimationQuestion(question=q) for q in result.questions],
                    confidence=result.confidence,
                )
                for result in results
            ],
        )

        stage = await self.pipeline_repository.get_or_create_stage(
            str(run.id), STAGE_PRIORIZACION
        )
        stage.status = PENDING_VALIDATION
        await self.pipeline_repository.update_stage(stage)
