from uuid import UUID

from src.application.use_cases.estimation_support import (
    build_estimation,
    get_project_story,
    project_context,
    resolve_agent_params,
)
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.estimation import Estimation, EstimationQuestion
from src.domain.models.user_story import CLASSIFIED
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.agent_client import AgentClientFactoryInterface, StoryToEstimate
from src.domain.services.encryption import EncryptionServiceInterface


class AnswerEstimationQuestionsUseCase:
    """Guarda las respuestas del equipo a las preguntas previas del agente y
    le pide volver a estimar esa historia con ese nuevo contexto."""

    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        agent_config_repository: AgentConfigRepositoryInterface,
        encryption_service: EncryptionServiceInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        estimation_repository: EstimationRepositoryInterface,
        agent_client_factory: AgentClientFactoryInterface,
    ):
        self.project_repository = project_repository
        self.agent_config_repository = agent_config_repository
        self.encryption_service = encryption_service
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.estimation_repository = estimation_repository
        self.agent_client_factory = agent_client_factory

    async def execute(
        self, project_id: UUID, user_id: UUID, story_id: UUID, answers: list[str | None]
    ) -> Estimation:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")
        epic, story = await get_project_story(
            project_id, story_id, self.user_story_repository, self.epic_repository
        )
        if story.status != CLASSIFIED:
            raise BusinessRuleViolationException(
                "Solo se puede re-estimar mientras la etapa 3 está abierta."
            )

        current = await self.estimation_repository.get_by_story_id(str(story_id))
        answered = [
            EstimationQuestion(question=q.question, answer=answer.strip())
            for q, answer in zip(current.questions if current else [], answers)
            if answer and answer.strip()
        ]
        if not answered:
            raise BusinessRuleViolationException(
                "Responde al menos una pregunta antes de pedir una nueva estimación."
            )

        params = await resolve_agent_params(
            user_id, self.agent_config_repository, self.encryption_service
        )
        client = self.agent_client_factory.get_client(params.provider)
        results = await client.estimate_user_stories(
            [
                StoryToEstimate(
                    id=str(story.id),
                    story_type=story.story_type,
                    epic_title=epic.title,
                    role=story.role,
                    need=story.need,
                    benefit=story.benefit,
                    acceptance_criteria=story.acceptance_criteria,
                    answered_questions=answered,
                )
            ],
            project_context(project),
            params,
        )
        result = results[0]

        # Las preguntas respondidas se conservan como contexto de la estimación.
        return await self.estimation_repository.upsert(
            build_estimation(
                story.id,
                story.story_type,
                result.factors,
                answered + [EstimationQuestion(question=q) for q in result.questions],
                result.confidence,
                adjusted_by_user=False,
            )
        )
