import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models.technical_spec import ApiEndpointSpec, StorySpec, TechnicalSpec
from src.domain.repositories.technical_spec_repository import (
    TechnicalSpecRepositoryInterface,
)
from src.infrastructure.database.models.technical_spec_model import TechnicalSpecModel


def _to_json(spec: TechnicalSpec) -> dict[str, Any]:
    return {
        "overview": spec.overview,
        "components": spec.components,
        "data_model": spec.data_model,
        "api_endpoints": [
            {"method": e.method, "path": e.path, "description": e.description}
            for e in spec.api_endpoints
        ],
        "risks": spec.risks,
        "stories": [
            {
                "story_id": str(s.story_id),
                "technical_notes": s.technical_notes,
                "tasks": s.tasks,
                "tests": s.tests,
            }
            for s in spec.stories
        ],
    }


class SqlAlchemyTechnicalSpecRepository(TechnicalSpecRepositoryInterface):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def upsert(self, spec: TechnicalSpec) -> TechnicalSpec:
        await self.session.execute(
            delete(TechnicalSpecModel).where(TechnicalSpecModel.epic_id == spec.epic_id)
        )
        model = TechnicalSpecModel(
            id=spec.id,
            project_id=spec.project_id,
            epic_id=spec.epic_id,
            content=_to_json(spec),
            generated_at=spec.generated_at or datetime.now(timezone.utc),
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_domain(model)

    async def list_by_project(self, project_id: str) -> list[TechnicalSpec]:
        try:
            parsed_id = uuid.UUID(project_id)
        except (ValueError, AttributeError, TypeError):
            return []
        result = await self.session.execute(
            select(TechnicalSpecModel).where(TechnicalSpecModel.project_id == parsed_id)
        )
        return [self._to_domain(model) for model in result.scalars().all()]

    @staticmethod
    def _to_domain(model: TechnicalSpecModel) -> TechnicalSpec:
        content = model.content or {}
        return TechnicalSpec(
            id=model.id,
            project_id=model.project_id,
            epic_id=model.epic_id,
            overview=content.get("overview", ""),
            components=content.get("components", []),
            data_model=content.get("data_model", []),
            api_endpoints=[ApiEndpointSpec(**e) for e in content.get("api_endpoints", [])],
            risks=content.get("risks", []),
            stories=[
                StorySpec(
                    story_id=uuid.UUID(s["story_id"]),
                    technical_notes=s.get("technical_notes"),
                    tasks=s.get("tasks", []),
                    tests=s.get("tests", []),
                )
                for s in content.get("stories", [])
            ],
            generated_at=model.generated_at,
        )
