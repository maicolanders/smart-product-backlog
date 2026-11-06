from dataclasses import dataclass
from uuid import UUID

PENDING = "pending"
RUNNING = "running"
PENDING_VALIDATION = "pending_validation"
COMPLETED = "completed"

STAGE_GENERACION_HU = 1
STAGE_CLASIFICACION = 2
STAGE_ESTIMACION = 3
STAGE_PRIORIZACION = 4
STAGE_SMART_BACKLOG = 5


@dataclass
class PipelineStage:
    id: UUID
    run_id: UUID
    stage_number: int
    status: str
