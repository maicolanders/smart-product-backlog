from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import UUID


@dataclass
class Project:
    id: UUID
    name: str
    description: str | None
    project_type: str | None
    created_at: datetime
    settings: dict[str, Any] = field(default_factory=dict)
