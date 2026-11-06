import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.hitl_validation import HitlValidation, ValidationHistoryEntry
from src.domain.models.pipeline_run import PipelineRun
from src.domain.models.pipeline_stage import PipelineStage
from src.domain.repositories.pipeline_repository import PipelineRepositoryInterface
from src.infrastructure.database.models.hitl_validation_model import HitlValidationModel
from src.infrastructure.database.models.pipeline_run_model import PipelineRunModel
from src.infrastructure.database.models.pipeline_stage_model import PipelineStageModel
from src.infrastructure.database.models.project_member_model import ProjectMemberModel
from src.infrastructure.database.models.project_model import ProjectModel
from src.infrastructure.database.models.user_model import UserModel


class SqlAlchemyPipelineRepository(PipelineRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create_run(self, project_id: str) -> PipelineRun:
        parsed_id = uuid.UUID(project_id)
        result = await self.session.execute(
            select(PipelineRunModel).where(PipelineRunModel.project_id == parsed_id)
        )
        model = result.scalar_one_or_none()
        if model is None:
            model = PipelineRunModel(
                id=uuid.uuid4(), project_id=parsed_id, status="pending", current_stage=1
            )
            self.session.add(model)
            await self.session.commit()
            await self.session.refresh(model)
        return self._run_to_domain(model)

    async def update_run(self, run: PipelineRun) -> PipelineRun:
        model = await self.session.get(PipelineRunModel, run.id)
        if model is None:
            raise ValueError(f"PipelineRun {run.id} no encontrado")
        model.status = run.status
        model.current_stage = run.current_stage
        await self.session.commit()
        await self.session.refresh(model)
        return self._run_to_domain(model)

    async def get_or_create_stage(self, run_id: str, stage_number: int) -> PipelineStage:
        parsed_run_id = uuid.UUID(run_id)
        result = await self.session.execute(
            select(PipelineStageModel).where(
                PipelineStageModel.run_id == parsed_run_id,
                PipelineStageModel.stage_number == stage_number,
            )
        )
        model = result.scalar_one_or_none()
        if model is None:
            model = PipelineStageModel(
                id=uuid.uuid4(),
                run_id=parsed_run_id,
                stage_number=stage_number,
                status="pending",
            )
            self.session.add(model)
            await self.session.commit()
            await self.session.refresh(model)
        return self._stage_to_domain(model)

    async def update_stage(self, stage: PipelineStage) -> PipelineStage:
        model = await self.session.get(PipelineStageModel, stage.id)
        if model is None:
            raise ValueError(f"PipelineStage {stage.id} no encontrado")
        model.status = stage.status
        await self.session.commit()
        await self.session.refresh(model)
        return self._stage_to_domain(model)

    async def create_hitl_validation(self, validation: HitlValidation) -> HitlValidation:
        model = HitlValidationModel(
            id=validation.id,
            stage_id=validation.stage_id,
            user_id=validation.user_id,
            decision=validation.decision,
            changes=validation.changes,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._validation_to_domain(model)

    @staticmethod
    def _run_to_domain(model: PipelineRunModel) -> PipelineRun:
        return PipelineRun(
            id=model.id,
            project_id=model.project_id,
            status=model.status,
            current_stage=model.current_stage,
        )

    @staticmethod
    def _stage_to_domain(model: PipelineStageModel) -> PipelineStage:
        return PipelineStage(
            id=model.id,
            run_id=model.run_id,
            stage_number=model.stage_number,
            status=model.status,
        )

    @staticmethod
    def _validation_to_domain(model: HitlValidationModel) -> HitlValidation:
        return HitlValidation(
            id=model.id,
            stage_id=model.stage_id,
            user_id=model.user_id,
            decision=model.decision,
            changes=model.changes,
            validated_at=model.validated_at,
        )

    async def list_validations_for_member(
        self,
        user_id: str,
        decision: str | None = None,
        page: int = 1,
        page_size: int = 20,
        project_id: str | None = None,
    ) -> tuple[list[ValidationHistoryEntry], int]:
        try:
            parsed_id = uuid.UUID(user_id)
            parsed_project_id = uuid.UUID(project_id) if project_id else None
        except (ValueError, AttributeError, TypeError):
            return [], 0

        member_projects = select(ProjectMemberModel.project_id).where(
            ProjectMemberModel.user_id == parsed_id
        )
        base_query = (
            select(
                HitlValidationModel,
                ProjectModel.id,
                ProjectModel.name,
                PipelineStageModel.stage_number,
                UserModel.first_name,
                UserModel.last_name,
            )
            .join(PipelineStageModel, PipelineStageModel.id == HitlValidationModel.stage_id)
            .join(PipelineRunModel, PipelineRunModel.id == PipelineStageModel.run_id)
            .join(ProjectModel, ProjectModel.id == PipelineRunModel.project_id)
            .join(UserModel, UserModel.id == HitlValidationModel.user_id)
            .where(ProjectModel.id.in_(member_projects))
        )
        if decision:
            base_query = base_query.where(HitlValidationModel.decision == decision)
        if parsed_project_id:
            base_query = base_query.where(ProjectModel.id == parsed_project_id)

        total = (
            await self.session.execute(select(func.count()).select_from(base_query.subquery()))
        ).scalar_one()
        rows = (
            await self.session.execute(
                base_query.order_by(HitlValidationModel.validated_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
            )
        ).all()

        return (
            [
                ValidationHistoryEntry(
                    validation=self._validation_to_domain(model),
                    project_id=project_id,
                    project_name=project_name,
                    stage_number=stage_number,
                    validated_by=f"{first_name} {last_name}".strip(),
                )
                for model, project_id, project_name, stage_number, first_name, last_name in rows
            ],
            total,
        )
