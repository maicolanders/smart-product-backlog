from dataclasses import dataclass
from datetime import date
from uuid import UUID

PLANNING = "planning"
DAILY = "daily"
REVIEW = "review"
RETRO = "retro"

# Categorías de la retrospectiva.
WENT_WELL = "went_well"
TO_IMPROVE = "to_improve"
ACTION = "action"
RETRO_CATEGORIES = (WENT_WELL, TO_IMPROVE, ACTION)

# Dimensiones del health check de la retro (escala 1-5).
HEALTH_DIMENSIONS = (
    "colaboracion",
    "carga_trabajo",
    "claridad_objetivos",
    "motivacion",
    "calidad_tecnica",
)
MIN_SCORE = 1
MAX_SCORE = 5


@dataclass
class Ceremony:
    id: UUID
    sprint_id: UUID
    type: str
    held_on: date
    notes: str | None = None
    created_by: UUID | None = None


@dataclass
class DailyEntry:
    id: UUID
    ceremony_id: UUID
    user_id: UUID
    yesterday: str | None
    today: str | None
    blockers: str | None
    # Ánimo del integrante ese día (1-5).
    mood: int


@dataclass
class RetroItem:
    id: UUID
    ceremony_id: UUID
    category: str
    text: str
    owner_id: UUID | None = None
    done: bool = False


@dataclass
class HealthScore:
    id: UUID
    ceremony_id: UUID
    user_id: UUID
    dimension: str
    score: int
