from dataclasses import dataclass
from uuid import UUID

from src.application.use_cases.get_final_backlog import GetFinalBacklogUseCase
from src.application.use_cases.scrum_support import (
    index_backlog,
    load_member_names,
    utc_today,
)
from src.domain.repositories.ceremony_repository import CeremonyRepositoryInterface
from src.domain.repositories.defect_repository import DefectRepositoryInterface
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.sprint_repository import SprintRepositoryInterface
from src.domain.repositories.user_repository import UserRepositoryInterface
from src.domain.services.backlog_consolidator import BacklogItem
from src.domain.services.scrum_metrics import ScrumData, ScrumMetrics, compute_scrum_metrics


@dataclass
class ScrumMetricsReport:
    project_name: str
    metrics: ScrumMetrics
    stories: dict[UUID, BacklogItem]
    member_names: dict[UUID, str]


class GetScrumMetricsUseCase:
    def __init__(
        self,
        sprint_repository: SprintRepositoryInterface,
        ceremony_repository: CeremonyRepositoryInterface,
        defect_repository: DefectRepositoryInterface,
        get_final_backlog: GetFinalBacklogUseCase,
        member_repository: ProjectMemberRepositoryInterface,
        user_repository: UserRepositoryInterface,
    ):
        self.sprint_repository = sprint_repository
        self.ceremony_repository = ceremony_repository
        self.defect_repository = defect_repository
        self.get_final_backlog = get_final_backlog
        self.member_repository = member_repository
        self.user_repository = user_repository

    async def execute(self, project_id: UUID) -> ScrumMetricsReport:
        backlog = await self.get_final_backlog.execute(project_id)
        stories = index_backlog(backlog)
        names = await load_member_names(self.member_repository, self.user_repository, project_id)
        sprints = await self.sprint_repository.list_by_project(str(project_id))
        sprint_ids = [str(sprint.id) for sprint in sprints]
        items = await self.sprint_repository.list_items(sprint_ids)
        ceremonies = await self.ceremony_repository.list_by_sprints(sprint_ids)
        ceremony_ids = [str(ceremony.id) for ceremony in ceremonies]

        metrics = compute_scrum_metrics(
            ScrumData(
                sprints=sprints,
                items=items,
                events=await self.sprint_repository.list_events([str(i.id) for i in items]),
                ceremonies=ceremonies,
                daily_entries=await self.ceremony_repository.list_daily_entries(ceremony_ids),
                health_scores=await self.ceremony_repository.list_health_scores(ceremony_ids),
                defects=await self.defect_repository.list_by_sprints(sprint_ids),
                assignees={story_id: item.story.assignee_id for story_id, item in stories.items()},
                member_ids=list(names),
                today=utc_today(),
            )
        )
        return ScrumMetricsReport(
            project_name=backlog.project.name,
            metrics=metrics,
            stories=stories,
            member_names=names,
        )
