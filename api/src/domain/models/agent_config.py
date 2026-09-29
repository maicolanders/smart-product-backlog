from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class AgentConfig:
    id: UUID
    project_id: UUID
    provider: str
    model_name: str | None
    base_url: str | None
    api_key_encrypted: str | None
    is_active: bool
    created_at: datetime
