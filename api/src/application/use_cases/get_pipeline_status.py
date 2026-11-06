from uuid import UUID

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.pipeline_run import PipelineRun
from src.domain.models.pipeline_stage import (
    STAGE_CLASIFICACION,
    STAGE_ESTIMACION,
    STAGE_GENERACION_HU,
    STAGE_PRIORIZACION,
    STAGE_SMART_BACKLOG,
    PipelineStage,
)
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.project_repository import ProjectRepositoryInterface

KNOWN_STAGES = (
    STAGE_GENERACION_HU,
    STAGE_CLASIFICACION,
    STAGE_ESTIMACION,
    STAGE_PRIORIZACION,
    STAGE_SMART_BACKLOG,
)


class GetPipelineStatusUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        pipeline_repository: PipelineRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.pipeline_repository = pipeline_repository

    async def execute(self, project_id: UUID) -> tuple[PipelineRun, list[PipelineStage]]:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        run = await self.pipeline_repository.get_or_create_run(str(project_id))
        stages = [
            await self.pipeline_repository.get_or_create_stage(str(run.id), stage_number)
            for stage_number in KNOWN_STAGES
        ]
        return run, stages
