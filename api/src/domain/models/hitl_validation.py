from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

APPROVED = "approved"
REJECTED = "rejected"


@dataclass
class HitlValidation:
    id: UUID
    stage_id: UUID
    user_id: UUID
    decision: str
    changes: str | None
    validated_at: datetime


@dataclass
class ValidationHistoryEntry:
    """Validación HITL con el contexto necesario para mostrarla en el historial."""

    validation: HitlValidation
    project_id: UUID
    project_name: str
    stage_number: int
    validated_by: str
