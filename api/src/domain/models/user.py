from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class User:
    id: UUID
    first_name: str
    last_name: str
    email: str
    password_hash: str
    role: str
    created_at: datetime
    team_id: UUID | None = None
