from dataclasses import dataclass
from uuid import UUID


@dataclass
class Epic:
    id: UUID
    project_id: UUID
    title: str
    description: str | None
