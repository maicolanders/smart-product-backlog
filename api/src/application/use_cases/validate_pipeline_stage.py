from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.hitl_validation import APPROVED, HitlValidation
from src.domain.models.pipeline_stage import (
    COMPLETED,
    PENDING,
    STAGE_CLASIFICACION,
    STAGE_ESTIMACION,
    STAGE_PRIORIZACION,
    STAGE_SMART_BACKLOG,
    PipelineStage,
)
from src.domain.models.pipeline_run import COMPLETED as RUN_COMPLETED
from src.domain.models.user_story import (
    CLASSIFIED,
    DRAFT,
    ESTIMATED,
    FINAL,
    PRIORITIZED,
    TYPE_IA,
)
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.estimation_repository import EstimationRepositoryInterface
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.domain.repositories.prioritization_repository import (
    PrioritizationRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface


class ValidatePipelineStageUseCase:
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
        if decision == APPROVED and stage_number == STAGE_ESTIMACION:
            await self._close_estimation_stage(project_id)
        if decision == APPROVED and stage_number == STAGE_PRIORIZACION:
            await self._close_prioritization_stage(project_id)
        if decision == APPROVED and stage_number == STAGE_SMART_BACKLOG:
            await self._close_smart_backlog_stage(project_id)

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
            if stage_number == STAGE_SMART_BACKLOG:
                run.status = RUN_COMPLETED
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

    async def _close_estimation_stage(self, project_id: UUID) -> None:
        epics = await self.epic_repository.list_by_project(str(project_id))
        stories = await self.user_story_repository.list_by_epic_ids(
            [str(epic.id) for epic in epics]
        )
        classified_stories = [s for s in stories if s.status == CLASSIFIED]
        estimations = await self.estimation_repository.get_by_story_ids(
            [str(s.id) for s in classified_stories]
        )

        # Una HU marcada como spike sí tiene puntaje: queda señalada para
        # investigarla antes de comprometer Story Points.
        incomplete = [
            s
            for s in classified_stories
            if (estimation := estimations.get(str(s.id))) is None or estimation.effort is None
        ]
        if incomplete:
            raise BusinessRuleViolationException(
                f"{len(incomplete)} historia(s) no tienen todos sus factores valorados. "
                "Complétalos o responde las preguntas del agente antes de aprobar esta etapa."
            )

        for story in classified_stories:
            story.status = ESTIMATED
            await self.user_story_repository.update(story)

    async def _close_prioritization_stage(self, project_id: UUID) -> None:
        epics = await self.epic_repository.list_by_project(str(project_id))
        stories = await self.user_story_repository.list_by_epic_ids(
            [str(epic.id) for epic in epics]
        )
        estimated_stories = [s for s in stories if s.status == ESTIMATED]
        prioritizations = await self.prioritization_repository.get_by_story_ids(
            [str(s.id) for s in estimated_stories]
        )

        incomplete = [
            s
            for s in estimated_stories
            if (p := prioritizations.get(str(s.id))) is None
            or p.score is None
            or p.priority is None
        ]
        if incomplete:
            raise BusinessRuleViolationException(
                f"{len(incomplete)} historia(s) no tienen todos los datos que pide el método "
                "de priorización. Complétalos o responde las preguntas del agente antes de "
                "aprobar esta etapa."
            )

        for story in estimated_stories:
            story.status = PRIORITIZED
            await self.user_story_repository.update(story)

    async def _close_smart_backlog_stage(self, project_id: UUID) -> None:
        """Aprobación final: las HU priorizadas pasan a la versión final."""
        epics = await self.epic_repository.list_by_project(str(project_id))
        stories = await self.user_story_repository.list_by_epic_ids(
            [str(epic.id) for epic in epics]
        )
        prioritized_stories = [s for s in stories if s.status == PRIORITIZED]
        if not prioritized_stories:
            raise BusinessRuleViolationException(
                "No hay historias priorizadas para consolidar. Aprueba primero la etapa 4."
            )

        for story in prioritized_stories:
            story.status = FINAL
            await self.user_story_repository.update(story)
