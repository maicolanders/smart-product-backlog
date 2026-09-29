from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

DEVELOPER = "developer"
SCRUM_MASTER = "scrum_master"
PRODUCT_OWNER = "product_owner"
STAKEHOLDER = "stakeholder"
OTHER = "other"


@dataclass
class TeamMember:
    id: UUID
    team_id: UUID
    user_id: UUID
    role: str
    joined_at: datetime
