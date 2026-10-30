from dataclasses import dataclass, field
from uuid import UUID

CONFIDENCE_LEVELS = ("baja", "media", "alta")


@dataclass
class EstimationFactor:
    key: str
    # None: el agente no tuvo información suficiente para valorarlo.
    value: int | None
    justification: str | None


@dataclass
class EstimationQuestion:
    question: str
    answer: str | None = None


@dataclass
class Estimation:
    id: UUID
    story_id: UUID
    factors: list[EstimationFactor] = field(default_factory=list)
    questions: list[EstimationQuestion] = field(default_factory=list)
    confidence: str | None = None
    # Puntaje preliminar de complejidad (no horas ni SP); None si falta algún factor.
    effort: float | None = None
    story_points: int | None = None
    needs_spike: bool = False
    adjusted_by_user: bool = False
