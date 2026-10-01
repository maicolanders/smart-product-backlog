from abc import ABC, abstractmethod

from src.domain.models.hitl_validation import HitlValidation
from src.domain.models.pipeline_run import PipelineRun
from src.domain.models.pipeline_stage import PipelineStage


class PipelineRepositoryInterface(ABC):
    @abstractmethod
    async def get_or_create_run(self, project_id: str) -> PipelineRun:
        """Un proyecto tiene un único pipeline_run activo a lo largo de su
        ciclo de vida; se crea la primera vez que se necesita."""
        pass

    @abstractmethod
    async def update_run(self, run: PipelineRun) -> PipelineRun:
        pass

    @abstractmethod
    async def get_or_create_stage(self, run_id: str, stage_number: int) -> PipelineStage:
        pass

    @abstractmethod
    async def update_stage(self, stage: PipelineStage) -> PipelineStage:
        pass

    @abstractmethod
    async def create_hitl_validation(self, validation: HitlValidation) -> HitlValidation:
        pass
