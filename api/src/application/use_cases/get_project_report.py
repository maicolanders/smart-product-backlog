from dataclasses import dataclass
from uuid import UUID

from src.application.use_cases.get_final_backlog import GetFinalBacklogUseCase
from src.application.use_cases.get_smart_backlog import SmartBacklog
from src.domain.models.hitl_validation import REJECTED, ValidationHistoryEntry
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.services.work_analysis import WorkAnalysis, analyze_work

# Un proyecto rara vez supera unas decenas de validaciones.
_MAX_VALIDATIONS = 500


@dataclass
class ProjectReport:
    backlog: SmartBacklog
    work: WorkAnalysis
    validations: list[ValidationHistoryEntry]

    @property
    def rejections_by_stage(self) -> dict[int, int]:
        counts: dict[int, int] = {}
        for entry in self.validations:
            if entry.validation.decision == REJECTED:
                counts[entry.stage_number] = counts.get(entry.stage_number, 0) + 1
        return counts


class GetProjectReportUseCase:
    def __init__(
        self,
        get_final_backlog: GetFinalBacklogUseCase,
        pipeline_repository: PipelineRepositoryInterface,
    ):
        self.get_final_backlog = get_final_backlog
        self.pipeline_repository = pipeline_repository

    async def execute(
        self, project_id: UUID, user_id: UUID, velocity: int, sprint_weeks: int
    ) -> ProjectReport:
        backlog = await self.get_final_backlog.execute(project_id)
        items = [item for group in backlog.epics for item in group.items]
        validations, _ = await self.pipeline_repository.list_validations_for_member(
            str(user_id), page_size=_MAX_VALIDATIONS, project_id=str(project_id)
        )
        return ProjectReport(
            backlog=backlog,
            work=analyze_work(items, velocity, sprint_weeks),
            validations=validations,
        )
