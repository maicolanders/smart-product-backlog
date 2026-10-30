from uuid import UUID

from src.application.use_cases.estimation_support import build_estimation, get_project_story
from src.domain.exceptions import BusinessRuleViolationException
from src.domain.models.estimation import Estimation, EstimationFactor, EstimationQuestion
from src.domain.models.user_story import CLASSIFIED
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.effort_calculator import factor_keys


class UpdateStoryEstimationUseCase:
    """Ajuste manual del equipo: cambia valores de factores y/o responde las
    preguntas del agente, y el backend recalcula el puntaje."""

    def __init__(
        self,
        user_story_repository: UserStoryRepositoryInterface,
        epic_repository: EpicRepositoryInterface,
        estimation_repository: EstimationRepositoryInterface,
    ):
        self.user_story_repository = user_story_repository
        self.epic_repository = epic_repository
        self.estimation_repository = estimation_repository

    async def execute(
        self,
        project_id: UUID,
        story_id: UUID,
        values: dict[str, int | None],
        answers: list[str | None] | None,
    ) -> Estimation:
        _, story = await get_project_story(
            project_id, story_id, self.user_story_repository, self.epic_repository
        )
        if story.status != CLASSIFIED:
            raise BusinessRuleViolationException(
                "Solo se pueden ajustar estimaciones mientras la etapa 3 está abierta."
            )

        current = await self.estimation_repository.get_by_story_id(str(story_id))
        current_factors = {f.key: f for f in current.factors} if current else {}
        factors = []
        for key in factor_keys(story.story_type):
            previous = current_factors.get(key) or EstimationFactor(key, None, None)
            factors.append(
                EstimationFactor(
                    key=key,
                    value=values.get(key, previous.value),
                    justification=previous.justification,
                )
            )

        questions = current.questions if current else []
        if answers is not None:
            questions = [
                EstimationQuestion(
                    question=q.question,
                    answer=(answers[i] or None) if i < len(answers) else q.answer,
                )
                for i, q in enumerate(questions)
            ]

        return await self.estimation_repository.upsert(
            build_estimation(
                story.id,
                story.story_type,
                factors,
                questions,
                current.confidence if current else None,
                adjusted_by_user=True,
            )
        )
