from datetime import date

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.ceremony import Ceremony, DailyEntry, HealthScore, RetroItem
from src.domain.repositories.ceremony_repository import CeremonyRepositoryInterface
from src.infrastructure.database.models.ceremony_model import (
    CeremonyModel,
    DailyEntryModel,
    HealthScoreModel,
    RetroItemModel,
)
from src.infrastructure.repositories.scrum_ids import parse_id, parse_ids


class SqlAlchemyCeremonyRepository(CeremonyRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def find(self, sprint_id: str, type: str, held_on: date | None = None) -> Ceremony | None:
        parsed = parse_id(sprint_id)
        if not parsed:
            return None
        query = select(CeremonyModel).where(
            CeremonyModel.sprint_id == parsed, CeremonyModel.type == type
        )
        if held_on:
            query = query.where(CeremonyModel.held_on == held_on)
        result = await self.session.execute(query.order_by(CeremonyModel.held_on).limit(1))
        model = result.scalar_one_or_none()
        return self._to_ceremony(model) if model else None

    async def save(self, ceremony: Ceremony) -> Ceremony:
        model = await self.session.get(CeremonyModel, ceremony.id)
        if model:
            model.notes = ceremony.notes
        else:
            model = CeremonyModel(
                id=ceremony.id,
                sprint_id=ceremony.sprint_id,
                type=ceremony.type,
                held_on=ceremony.held_on,
                notes=ceremony.notes,
                created_by=ceremony.created_by,
            )
            self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_ceremony(model)

    async def list_by_sprints(self, sprint_ids: list[str]) -> list[Ceremony]:
        parsed = parse_ids(sprint_ids)
        if not parsed:
            return []
        result = await self.session.execute(
            select(CeremonyModel).where(CeremonyModel.sprint_id.in_(parsed))
        )
        return [self._to_ceremony(model) for model in result.scalars().all()]

    async def save_daily_entry(self, entry: DailyEntry) -> DailyEntry:
        result = await self.session.execute(
            select(DailyEntryModel).where(
                DailyEntryModel.ceremony_id == entry.ceremony_id,
                DailyEntryModel.user_id == entry.user_id,
            )
        )
        model = result.scalar_one_or_none()
        if not model:
            model = DailyEntryModel(
                id=entry.id, ceremony_id=entry.ceremony_id, user_id=entry.user_id
            )
            self.session.add(model)
        model.yesterday = entry.yesterday
        model.today = entry.today
        model.blockers = entry.blockers
        model.mood = entry.mood
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_daily(model)

    async def list_daily_entries(self, ceremony_ids: list[str]) -> list[DailyEntry]:
        parsed = parse_ids(ceremony_ids)
        if not parsed:
            return []
        result = await self.session.execute(
            select(DailyEntryModel).where(DailyEntryModel.ceremony_id.in_(parsed))
        )
        return [self._to_daily(model) for model in result.scalars().all()]

    async def add_retro_item(self, item: RetroItem) -> RetroItem:
        model = RetroItemModel(
            id=item.id,
            ceremony_id=item.ceremony_id,
            category=item.category,
            text=item.text,
            owner_id=item.owner_id,
            done=item.done,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_retro_item(model)

    async def get_retro_item(self, item_id: str) -> RetroItem | None:
        parsed = parse_id(item_id)
        model = await self.session.get(RetroItemModel, parsed) if parsed else None
        return self._to_retro_item(model) if model else None

    async def update_retro_item(self, item: RetroItem) -> RetroItem:
        model = await self.session.get(RetroItemModel, item.id)
        model.done = item.done
        model.owner_id = item.owner_id
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_retro_item(model)

    async def delete_retro_item(self, item_id: str) -> None:
        parsed = parse_id(item_id)
        if parsed:
            await self.session.execute(delete(RetroItemModel).where(RetroItemModel.id == parsed))
            await self.session.commit()

    async def list_retro_items(self, ceremony_id: str) -> list[RetroItem]:
        parsed = parse_id(ceremony_id)
        if not parsed:
            return []
        result = await self.session.execute(
            select(RetroItemModel).where(RetroItemModel.ceremony_id == parsed)
        )
        return [self._to_retro_item(model) for model in result.scalars().all()]

    async def replace_health_scores(
        self, ceremony_id: str, user_id: str, scores: list[HealthScore]
    ) -> None:
        parsed_ceremony, parsed_user = parse_id(ceremony_id), parse_id(user_id)
        await self.session.execute(
            delete(HealthScoreModel).where(
                HealthScoreModel.ceremony_id == parsed_ceremony,
                HealthScoreModel.user_id == parsed_user,
            )
        )
        self.session.add_all(
            HealthScoreModel(
                id=score.id,
                ceremony_id=score.ceremony_id,
                user_id=score.user_id,
                dimension=score.dimension,
                score=score.score,
            )
            for score in scores
        )
        await self.session.commit()

    async def list_health_scores(self, ceremony_ids: list[str]) -> list[HealthScore]:
        parsed = parse_ids(ceremony_ids)
        if not parsed:
            return []
        result = await self.session.execute(
            select(HealthScoreModel).where(HealthScoreModel.ceremony_id.in_(parsed))
        )
        return [
            HealthScore(
                id=model.id,
                ceremony_id=model.ceremony_id,
                user_id=model.user_id,
                dimension=model.dimension,
                score=model.score,
            )
            for model in result.scalars().all()
        ]

    @staticmethod
    def _to_ceremony(model: CeremonyModel) -> Ceremony:
        return Ceremony(
            id=model.id,
            sprint_id=model.sprint_id,
            type=model.type,
            held_on=model.held_on,
            notes=model.notes,
            created_by=model.created_by,
        )

    @staticmethod
    def _to_daily(model: DailyEntryModel) -> DailyEntry:
        return DailyEntry(
            id=model.id,
            ceremony_id=model.ceremony_id,
            user_id=model.user_id,
            yesterday=model.yesterday,
            today=model.today,
            blockers=model.blockers,
            mood=model.mood,
        )

    @staticmethod
    def _to_retro_item(model: RetroItemModel) -> RetroItem:
        return RetroItem(
            id=model.id,
            ceremony_id=model.ceremony_id,
            category=model.category,
            text=model.text,
            owner_id=model.owner_id,
            done=model.done,
        )
