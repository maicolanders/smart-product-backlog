from uuid import UUID

from src.application.use_cases.prioritization_support import METHOD_SETTING, recompute_order
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.pipeline_stage import COMPLETED, STAGE_PRIORIZACION
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.priority_calculator import METHODS


class SetPrioritizationMethodUseCase:
    """Cambia el método del proyecto y recalcula el orden de todas las HU
    con los datos ya valorados (no vuelve a llamar al agente)."""

    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        pipeline_repository: PipelineRepositoryInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
        estimation_repository: EstimationRepositoryInterface,
        prioritization_repository: PrioritizationRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.pipeline_repository = pipeline_repository
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository
        self.estimation_repository = estimation_repository
        self.prioritization_repository = prioritization_repository

    async def execute(self, project_id: UUID, method: str) -> None:
        if method not in METHODS:
            raise BusinessRuleViolationException(f"Método de priorización no válido: {method}")
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        run = await self.pipeline_repository.get_or_create_run(str(project_id))
        stage = await self.pipeline_repository.get_or_create_stage(
            str(run.id), STAGE_PRIORIZACION
        )
        if stage.status == COMPLETED:
            raise BusinessRuleViolationException(
                "La etapa 4 ya fue aprobada; el método ya no se puede cambiar."
            )

        await self.project_repository.update_settings(
            str(project_id), {**project.settings, METHOD_SETTING: method}
        )
        await recompute_order(
            project_id,
            method,
            self.epic_repository,
            self.user_story_repository,
            self.estimation_repository,
            self.prioritization_repository,
        )
