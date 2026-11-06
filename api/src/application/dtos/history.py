from datetime import datetime

from pydantic import BaseModel


class ValidationHistoryItemDTO(BaseModel):
    id: str
    project_id: str
    project_name: str
    stage_number: int
    decision: str
    changes: str | None
    validated_by: str
    validated_at: datetime


class ValidationHistoryResponseDTO(BaseModel):
    items: list[ValidationHistoryItemDTO]
    total: int
    page: int
    page_size: int
