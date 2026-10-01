from dataclasses import dataclass
from uuid import UUID

TYPE_IA = "IA"
TYPE_TRADICIONAL = "Tradicional"


@dataclass
class Classification:
    id: UUID
    story_id: UUID
    type: str
    justification: str | None
