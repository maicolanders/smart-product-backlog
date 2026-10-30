from dataclasses import dataclass, field
from uuid import UUID

from src.domain.models.estimation import EstimationFactor, EstimationQuestion


@dataclass
class Prioritization:
    id: UUID
    story_id: UUID
    method: str
    # Factores de valor (1-5) y preguntas previas: misma forma que en la
    # estimación, por eso se reutilizan esas clases.
    factors: list[EstimationFactor] = field(default_factory=list)
    moscow: str | None = None
    moscow_justification: str | None = None
    questions: list[EstimationQuestion] = field(default_factory=list)
    confidence: str | None = None
    # Puntaje del método vigente; None si falta algún dato para calcularlo.
    score: float | None = None
    # Posición en el backlog (1 = más prioritaria).
    priority: int | None = None
    adjusted_by_user: bool = False
