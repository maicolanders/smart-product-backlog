from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

# Estados del sprint.
PLANNED = "planned"
ACTIVE = "active"
CLOSED = "closed"
OPEN_STATUSES = (PLANNED, ACTIVE)

# Columnas del tablero.
TODO = "todo"
IN_PROGRESS = "in_progress"
REVIEW = "review"
DONE = "done"
BOARD_STATUSES = (TODO, IN_PROGRESS, REVIEW, DONE)
WIP_STATUSES = (IN_PROGRESS, REVIEW)

# Resultado de la Sprint Review.
ACCEPTED = "accepted"
REJECTED = "rejected"
REVIEW_RESULTS = (ACCEPTED, REJECTED)


@dataclass
class Sprint:
    id: UUID
    project_id: UUID
    number: int
    goal: str | None
    start_date: date
    end_date: date
    status: str = PLANNED
    # SP comprometidos al iniciar el sprint (foto del Planning).
    committed_points: int = 0
    created_at: datetime | None = None


@dataclass
class SprintItem:
    id: UUID
    sprint_id: UUID
    story_id: UUID
    # SP de la HU al planificarla: las métricas no cambian si luego se reestima.
    story_points: int
    board_status: str = TODO
    review_result: str | None = None
    # True si la HU ya estuvo en un sprint anterior sin completarse.
    carried_over: bool = False
    started_at: datetime | None = None
    done_at: datetime | None = None

    @property
    def completed(self) -> bool:
        return self.board_status == DONE and self.review_result != REJECTED


@dataclass
class SprintItemEvent:
    id: UUID
    sprint_item_id: UUID
    from_status: str
    to_status: str
    changed_by: UUID | None
    changed_at: datetime
