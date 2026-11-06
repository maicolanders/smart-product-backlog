from dataclasses import dataclass
from uuid import UUID

from src.application.use_cases.prioritization_support import (
    current_method,
    load_project_stories,
)
from src.domain.exceptions import EntityNotFoundException
from src.domain.models.pipeline_stage import COMPLETED, STAGE_SMART_BACKLOG
from src.domain.models.project import Project
from src.domain.models.user_story import FINAL, PRIORITIZED
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.backlog_consolidator import (
    BacklogItem,
    BacklogSummary,
    EpicBacklog,
    consolidate,
    summarize,
)


@dataclass
class SmartBacklog:
    project: Project
    method: str
    # True cuando la aprobación final (HITL 5) ya cerró el backlog.
    approved: bool
    epics: list[EpicBacklog]
    summary: BacklogSummary


class GetSmartBacklogUseCase:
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

    async def execute(self, project_id: UUID) -> SmartBacklog:
        """Backlog consolidado con las HU que aprobaron la etapa 4."""
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        epics_by_id, stories = await load_project_stories(
            project_id, self.epic_repository, self.user_story_repository
        )
        stories = [s for s in stories if s.status in (PRIORITIZED, FINAL)]
        story_ids = [str(s.id) for s in stories]
        estimations = await self.estimation_repository.get_by_story_ids(story_ids)
        prioritizations = await self.prioritization_repository.get_by_story_ids(story_ids)

        groups = consolidate(
            [
                BacklogItem(
                    epic=epics_by_id[s.epic_id],
                    story=s,
                    estimation=estimations.get(str(s.id)),
                    prioritization=prioritizations.get(str(s.id)),
                )
                for s in stories
            ]
        )

        run = await self.pipeline_repository.get_or_create_run(str(project_id))
        stage = await self.pipeline_repository.get_or_create_stage(
            str(run.id), STAGE_SMART_BACKLOG
        )

        return SmartBacklog(
            project=project,
            method=current_method(project),
            approved=stage.status == COMPLETED,
            epics=groups,
            summary=summarize(groups),
        )
