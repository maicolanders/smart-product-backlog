from uuid import UUID

from src.application.use_cases.get_final_backlog import GetFinalBacklogUseCase
from src.application.use_cases.get_smart_backlog import SmartBacklog
from src.domain.models.technical_spec import TechnicalSpec
from src.domain.repositories.technical_spec_repository import (
    TechnicalSpecRepositoryInterface,
)


class GetTechnicalSpecUseCase:
    """Backlog final y la spec vigente de cada épica (las épicas aún sin spec
    no aparecen en el diccionario)."""

    def __init__(
        self,
        get_final_backlog: GetFinalBacklogUseCase,
        technical_spec_repository: TechnicalSpecRepositoryInterface,
    ):
        self.get_final_backlog = get_final_backlog
        self.technical_spec_repository = technical_spec_repository

    async def execute(self, project_id: UUID) -> tuple[SmartBacklog, dict[UUID, TechnicalSpec]]:
        backlog = await self.get_final_backlog.execute(project_id)
        specs = await self.technical_spec_repository.list_by_project(str(project_id))
        return backlog, {spec.epic_id: spec for spec in specs}
