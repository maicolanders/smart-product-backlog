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
