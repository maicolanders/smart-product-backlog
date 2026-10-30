from dataclasses import dataclass, field
from uuid import UUID

DRAFT = "draft"
CLASSIFIED = "classified"
ESTIMATED = "estimated"
PRIORITIZED = "prioritized"

TYPE_IA = "IA"
TYPE_TRADICIONAL = "Tradicional"


@dataclass
class UserStory:
    id: UUID
    epic_id: UUID
    role: str | None
    need: str | None
    benefit: str | None
    story_type: str | None
    status: str
    assignee_id: UUID | None = None
    agent_config_id: UUID | None = None
    acceptance_criteria: list[str] = field(default_factory=list)
