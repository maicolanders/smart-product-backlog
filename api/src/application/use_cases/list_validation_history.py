from uuid import UUID

from src.domain.models.hitl_validation import ValidationHistoryEntry
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface


class ListValidationHistoryUseCase:
    """Historial de validaciones HITL de los proyectos del usuario."""

    def __init__(self, pipeline_repository: PipelineRepositoryInterface):
        self.pipeline_repository = pipeline_repository

    async def execute(
        self,
        user_id: UUID,
        decision: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[ValidationHistoryEntry], int]:
        return await self.pipeline_repository.list_validations_for_member(
            str(user_id), decision=decision, page=page, page_size=page_size
        )
