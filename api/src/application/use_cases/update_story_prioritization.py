from uuid import UUID

from src.application.use_cases.estimation_support import get_project_story
from src.application.use_cases.prioritization_support import (
    current_method,
    ensure_stage_open,
    recompute_order,
)
from src.domain.exceptions import EntityNotFoundException
from src.domain.models.estimation import EstimationFactor, EstimationQuestion
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.priority_calculator import VALUE_FACTORS


class UpdateStoryPrioritizationUseCase:
    """Ajuste manual del equipo: cambia factores de valor, la categoría
    MoSCoW y/o responde las preguntas del agente; luego se recalcula el orden."""

    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        estimation_repository: EstimationRepositoryInterface,
        prioritization_repository: PrioritizationRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.estimation_repository = estimation_repository
        self.prioritization_repository = prioritization_repository

    async def execute(
        self,
        project_id: UUID,
        story_id: UUID,
        values: dict[str, int | None],
        moscow: str | None,
        update_moscow: bool,
        answers: list[str | None] | None,
    ) -> None:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")
        _, story = await get_project_story(
            project_id, story_id, self.user_story_repository, self.epic_repository
        )
        ensure_stage_open(story)

        prioritization = (
            await self.prioritization_repository.get_by_story_ids([str(story_id)])
        ).get(str(story_id))
        if not prioritization:
            raise EntityNotFoundException(
                "Esta historia aún no tiene una priorización. Pídela primero al agente."
            )

        current = {f.key: f for f in prioritization.factors}
        prioritization.factors = [
            EstimationFactor(
                key=key,
                value=values.get(key, current[key].value if key in current else None),
                justification=current[key].justification if key in current else None,
            )
            for key in VALUE_FACTORS
        ]
        if update_moscow:
            prioritization.moscow = moscow
        if answers is not None:
            prioritization.questions = [
                EstimationQuestion(
                    question=q.question,
                    answer=(answers[i] or None) if i < len(answers) else q.answer,
                )
                for i, q in enumerate(prioritization.questions)
            ]
        prioritization.adjusted_by_user = True

        await recompute_order(
            project_id,
            current_method(project),
            self.epic_repository,
            self.user_story_repository,
            self.estimation_repository,
            self.prioritization_repository,
            changed=[prioritization],
        )
