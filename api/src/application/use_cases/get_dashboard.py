from dataclasses import dataclass
from uuid import UUID

from src.domain.models.hitl_validation import APPROVED, REJECTED, ValidationHistoryEntry
from src.domain.models.pipeline_stage import STAGE_SMART_BACKLOG
from src.domain.models.project import ProjectListEntry, ProjectStoryTotals
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.project_repository import ProjectRepositoryInterface

_MAX_PROJECTS = 500
_RECENT_VALIDATIONS = 6


@dataclass
class DashboardProject:
    entry: ProjectListEntry
    totals: ProjectStoryTotals

    @property
    def completed(self) -> bool:
        return self.entry.current_stage > STAGE_SMART_BACKLOG


@dataclass
class Dashboard:
    projects: list[DashboardProject]
    approved_validations: int
    rejected_validations: int
    recent_validations: list[ValidationHistoryEntry]

    @property
    def projects_by_stage(self) -> dict[int, int]:
        counts: dict[int, int] = {}
        for project in self.projects:
            stage = project.entry.current_stage
            counts[stage] = counts.get(stage, 0) + 1
        return counts


class GetDashboardUseCase:
    """Indicadores de todos los proyectos en los que participa el usuario."""

    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        pipeline_repository: PipelineRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.pipeline_repository = pipeline_repository

    async def execute(self, user_id: UUID) -> Dashboard:
        entries, _ = await self.project_repository.list_by_user(
            str(user_id), page_size=_MAX_PROJECTS
        )
        totals = await self.project_repository.story_totals(
            [str(e.project.id) for e in entries]
        )
        recent, _ = await self.pipeline_repository.list_validations_for_member(
            str(user_id), page_size=_RECENT_VALIDATIONS
        )
        _, approved = await self.pipeline_repository.list_validations_for_member(
            str(user_id), decision=APPROVED, page_size=1
        )
        _, rejected = await self.pipeline_repository.list_validations_for_member(
            str(user_id), decision=REJECTED, page_size=1
        )
        return Dashboard(
            projects=[
                DashboardProject(
                    entry=e, totals=totals.get(str(e.project.id), ProjectStoryTotals())
                )
                for e in entries
            ],
            approved_validations=approved,
            rejected_validations=rejected,
            recent_validations=recent,
        )
