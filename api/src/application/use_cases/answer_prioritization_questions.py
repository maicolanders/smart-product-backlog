from uuid import UUID

from src.application.use_cases.estimation_support import (
    get_project_story,
    project_context,
    resolve_agent_params,
)
from src.application.use_cases.prioritization_support import (
    current_method,
    ensure_stage_open,
    recompute_order,
)
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.estimation import EstimationQuestion
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.agent_client import AgentClientFactoryInterface, StoryToPrioritize
from src.domain.services.effort_calculator import job_size
from src.domain.services.encryption import EncryptionServiceInterface


class AnswerPrioritizationQuestionsUseCase:
    """Guarda las respuestas del equipo a las preguntas del agente y le pide
    volver a valorar esa historia con ese nuevo contexto."""

    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        agent_config_repository: AgentConfigRepositoryInterface,
        encryption_service: EncryptionServiceInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        estimation_repository: EstimationRepositoryInterface,
        prioritization_repository: PrioritizationRepositoryInterface,
        agent_client_factory: AgentClientFactoryInterface,
    ):
        self.project_repository = project_repository
        self.agent_config_repository = agent_config_repository
        self.encryption_service = encryption_service
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.estimation_repository = estimation_repository
        self.prioritization_repository = prioritization_repository
        self.agent_client_factory = agent_client_factory

    async def execute(
        self, project_id: UUID, user_id: UUID, story_id: UUID, answers: list[str | None]
    ) -> None:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")
        epic, story = await get_project_story(
            project_id, story_id, self.user_story_repository, self.epic_repository
        )
        ensure_stage_open(story)

        prioritization = (
            await self.prioritization_repository.get_by_story_ids([str(story_id)])
        ).get(str(story_id))
        answered = [
            EstimationQuestion(question=q.question, answer=answer.strip())
            for q, answer in zip(prioritization.questions if prioritization else [], answers)
            if answer and answer.strip()
        ]
        if not prioritization or not answered:
            raise BusinessRuleViolationException(
                "Responde al menos una pregunta antes de pedir una nueva priorización."
            )

        estimation = await self.estimation_repository.get_by_story_id(str(story_id))
        params = await resolve_agent_params(
            user_id, self.agent_config_repository, self.encryption_service
        )
        client = self.agent_client_factory.get_client(params.provider)
        [result] = await client.prioritize_user_stories(
            [
                StoryToPrioritize(
                    id=str(story.id),
                    story_type=story.story_type,
                    epic_title=epic.title,
                    role=story.role,
                    need=story.need,
                    benefit=story.benefit,
                    acceptance_criteria=story.acceptance_criteria,
                    story_points=(
                        job_size(estimation.effort, estimation.story_points)
                        if estimation
                        else None
                    ),
                    answered_questions=answered,
                )
            ],
            project_context(project),
            params,
        )

        # Las preguntas respondidas se conservan como contexto de la priorización.
        prioritization.factors = result.factors
        prioritization.moscow = result.moscow
        prioritization.moscow_justification = result.moscow_justification
        prioritization.questions = answered + [
            EstimationQuestion(question=q) for q in result.questions
        ]
        prioritization.confidence = result.confidence
        prioritization.adjusted_by_user = False
        await recompute_order(
            project_id,
            current_method(project),
            self.epic_repository,
            self.user_story_repository,
            self.estimation_repository,
            self.prioritization_repository,
            changed=[prioritization],
        )
