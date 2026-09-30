from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.hitl_validation import APPROVED, HitlValidation
from src.domain.models.pipeline_stage import (
    COMPLETED,
    PENDING,
    STAGE_GENERACION_HU,
    PipelineStage,
)
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.project_repository import ProjectRepositoryInterface


class ValidatePipelineStageUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        pipeline_repository: PipelineRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.pipeline_repository = pipeline_repository

    async def execute(
        self,
        project_id: UUID,
        user_id: UUID,
        decision: str,
        changes: str | None,
    ) -> PipelineStage:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        run = await self.pipeline_repository.get_or_create_run(str(project_id))
        stage = await self.pipeline_repository.get_or_create_stage(
            str(run.id), STAGE_GENERACION_HU
        )

        await self.pipeline_repository.create_hitl_validation(
            HitlValidation(
                id=uuid4(),
                stage_id=stage.id,
                user_id=user_id,
                decision=decision,
                changes=changes,
                validated_at=datetime.now(timezone.utc),
            )
        )

        if decision == APPROVED:
            stage.status = COMPLETED
            stage = await self.pipeline_repository.update_stage(stage)
            run.current_stage = STAGE_GENERACION_HU + 1
            await self.pipeline_repository.update_run(run)
        else:
            stage.status = PENDING
            stage = await self.pipeline_repository.update_stage(stage)

        return stage
