from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

SEVERITIES = ("baja", "media", "alta")


@dataclass
class Defect:
    id: UUID
    sprint_id: UUID
    story_id: UUID | None
    title: str
    severity: str
    # True si el defecto llegó a producción (escapó al sprint).
    escaped: bool = False
    created_at: datetime | None = None
    resolved_at: datetime | None = None
