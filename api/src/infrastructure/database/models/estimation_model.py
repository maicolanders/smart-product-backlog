import uuid
from decimal import Decimal
from typing import Any

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from src.infrastructure.database.base import Base


class EstimationModel(Base):
    __tablename__ = "estimation"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    story_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("user_story.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    effort: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    uncertainty: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    factors: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, nullable=False, server_default=text("'[]'::jsonb"), default=list
    )
    questions: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, nullable=False, server_default=text("'[]'::jsonb"), default=list
    )
    confidence: Mapped[str | None] = mapped_column(String(10), nullable=True)
    story_points: Mapped[int | None] = mapped_column(Integer, nullable=True)
    needs_spike: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false"), default=False
    )
    adjusted_by_user: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("false"), default=False
    )
