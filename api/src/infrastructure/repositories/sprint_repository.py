from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.sprint import Sprint, SprintItem, SprintItemEvent
from src.domain.repositories.sprint_repository import SprintRepositoryInterface
from src.infrastructure.database.models.sprint_model import (
    SprintItemEventModel,
    SprintItemModel,
    SprintModel,
)
from src.infrastructure.repositories.scrum_ids import parse_id, parse_ids

_SPRINT_FIELDS = ("goal", "start_date", "end_date", "status", "committed_points")
_ITEM_FIELDS = ("board_status", "review_result", "carried_over", "started_at", "done_at")


class SqlAlchemySprintRepository(SprintRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, sprint: Sprint, items: list[SprintItem]) -> Sprint:
        model = SprintModel(
            id=sprint.id,
            project_id=sprint.project_id,
            number=sprint.number,
            goal=sprint.goal,
            start_date=sprint.start_date,
            end_date=sprint.end_date,
            status=sprint.status,
            committed_points=sprint.committed_points,
        )
        self.session.add(model)
        await self.session.flush()
        self.session.add_all(
            SprintItemModel(
                id=item.id,
                sprint_id=item.sprint_id,
                story_id=item.story_id,
                story_points=item.story_points,
                board_status=item.board_status,
                carried_over=item.carried_over,
            )
            for item in items
        )
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_sprint(model)

    async def get_by_id(self, sprint_id: str) -> Sprint | None:
        parsed = parse_id(sprint_id)
        model = await self.session.get(SprintModel, parsed) if parsed else None
        return self._to_sprint(model) if model else None

    async def list_by_project(self, project_id: str) -> list[Sprint]:
        parsed = parse_id(project_id)
        if not parsed:
            return []
        result = await self.session.execute(
            select(SprintModel)
            .where(SprintModel.project_id == parsed)
            .order_by(SprintModel.number)
        )
        return [self._to_sprint(model) for model in result.scalars().all()]

    async def update(self, sprint: Sprint) -> Sprint:
        model = await self.session.get(SprintModel, sprint.id)
        for name in _SPRINT_FIELDS:
            setattr(model, name, getattr(sprint, name))
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_sprint(model)

    async def delete(self, sprint_id: str) -> None:
        parsed = parse_id(sprint_id)
        if parsed:
            await self.session.execute(delete(SprintModel).where(SprintModel.id == parsed))
            await self.session.commit()

    async def list_items(self, sprint_ids: list[str]) -> list[SprintItem]:
        parsed = parse_ids(sprint_ids)
        if not parsed:
            return []
        result = await self.session.execute(
            select(SprintItemModel).where(SprintItemModel.sprint_id.in_(parsed))
        )
        return [self._to_item(model) for model in result.scalars().all()]

    async def get_item(self, item_id: str) -> SprintItem | None:
        parsed = parse_id(item_id)
        model = await self.session.get(SprintItemModel, parsed) if parsed else None
        return self._to_item(model) if model else None

    async def update_item(self, item: SprintItem, event: SprintItemEvent | None) -> SprintItem:
        model = await self.session.get(SprintItemModel, item.id)
        for name in _ITEM_FIELDS:
            setattr(model, name, getattr(item, name))
        if event:
            self.session.add(
                SprintItemEventModel(
                    id=event.id,
                    sprint_item_id=event.sprint_item_id,
                    from_status=event.from_status,
                    to_status=event.to_status,
                    changed_by=event.changed_by,
                    changed_at=event.changed_at,
                )
            )
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_item(model)

    async def list_events(self, item_ids: list[str]) -> list[SprintItemEvent]:
        parsed = parse_ids(item_ids)
        if not parsed:
            return []
        result = await self.session.execute(
            select(SprintItemEventModel)
            .where(SprintItemEventModel.sprint_item_id.in_(parsed))
            .order_by(SprintItemEventModel.changed_at)
        )
        return [
            SprintItemEvent(
                id=model.id,
                sprint_item_id=model.sprint_item_id,
                from_status=model.from_status,
                to_status=model.to_status,
                changed_by=model.changed_by,
                changed_at=model.changed_at,
            )
            for model in result.scalars().all()
        ]

    @staticmethod
    def _to_sprint(model: SprintModel) -> Sprint:
        return Sprint(
            id=model.id,
            project_id=model.project_id,
            number=model.number,
            goal=model.goal,
            start_date=model.start_date,
            end_date=model.end_date,
            status=model.status,
            committed_points=model.committed_points,
            created_at=model.created_at,
        )

    @staticmethod
    def _to_item(model: SprintItemModel) -> SprintItem:
        return SprintItem(
            id=model.id,
            sprint_id=model.sprint_id,
            story_id=model.story_id,
            story_points=model.story_points,
            board_status=model.board_status,
            review_result=model.review_result,
            carried_over=model.carried_over,
            started_at=model.started_at,
            done_at=model.done_at,
        )
