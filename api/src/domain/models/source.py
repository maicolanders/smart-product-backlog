from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

UPLOADED = "uploaded"
PROCESSED = "processed"


@dataclass
class Source:
    id: UUID
    project_id: UUID
    type: str
    file_name: str | None
    storage_path: str | None
    status: str
    created_at: datetime
    uploaded_by: UUID | None = None
