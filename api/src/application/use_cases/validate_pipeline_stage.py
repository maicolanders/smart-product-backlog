from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.hitl_validation import APPROVED, HitlValidation
from src.domain.models.pipeline_stage import COMPLETED, PENDING, STAGE_CLASIFICACION, PipelineStage
from src.domain.models.user_story import CLASSIFIED, DRAFT, TYPE_IA
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface


class ValidatePipelineStageUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        pipeline_repository: PipelineRepositoryInterface,
        epic_repository: EpicRepositoryInterface,
        user_story_repository: UserStoryRepositoryInterface,
    ):
        self.project_repository = project_repository
        self.pipeline_repository = pipeline_repository
        self.epic_repository = epic_repository
        self.user_story_repository = user_story_repository

    async def execute(
        self,
        project_id: UUID,
        user_id: UUID,
        stage_number: int,
        decision: str,
        changes: str | None,
    ) -> PipelineStage:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        run = await self.pipeline_repository.get_or_create_run(str(project_id))
        stage = await self.pipeline_repository.get_or_create_stage(
            str(run.id), stage_number
        )

        if decision == APPROVED and stage_number == STAGE_CLASIFICACION:
            await self._close_classification_stage(project_id)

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
            run.current_stage = stage_number + 1
            await self.pipeline_repository.update_run(run)
        else:
            stage.status = PENDING
            stage = await self.pipeline_repository.update_stage(stage)

        return stage

    async def _close_classification_stage(self, project_id: UUID) -> None:
        epics = await self.epic_repository.list_by_project(str(project_id))
        stories = await self.user_story_repository.list_by_epic_ids(
            [str(epic.id) for epic in epics]
        )
        draft_stories = [s for s in stories if s.status == DRAFT]

        unclassified = [s for s in draft_stories if not s.story_type]
        if unclassified:
            raise BusinessRuleViolationException(
                f"{len(unclassified)} historia(s) todavía no tienen una clasificación "
                "(IA/Tradicional). Clasifícalas antes de aprobar esta etapa."
            )
        missing_assignee = [
            s
            for s in draft_stories
            if (s.agent_config_id if s.story_type == TYPE_IA else s.assignee_id) is None
        ]
        if missing_assignee:
            raise BusinessRuleViolationException(
                f"{len(missing_assignee)} historia(s) no tienen responsable asignado (agente para IA, "
                "miembro del proyecto para Tradicional). "
                "Asígnalo antes de aprobar esta etapa."
            )

        for story in draft_stories:
            story.status = CLASSIFIED
            await self.user_story_repository.update(story)
