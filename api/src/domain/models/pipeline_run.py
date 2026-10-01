from dataclasses import dataclass
from uuid import UUID

PENDING = "pending"
IN_PROGRESS = "in_progress"


@dataclass
class PipelineRun:
    id: UUID
    project_id: UUID
    status: str
    current_stage: int
