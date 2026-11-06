from typing import Literal

from fastapi import APIRouter, Depends, Query

from src.application.dtos.history import ValidationHistoryItemDTO, ValidationHistoryResponseDTO
from src.application.use_cases.list_validation_history import ListValidationHistoryUseCase
from src.domain.models.hitl_validation import ValidationHistoryEntry
from src.domain.models.user import User
from src.presentation.dependencies import get_current_user, get_list_validation_history_use_case

router = APIRouter(prefix="/history", tags=["History"])


def to_history_item(row: ValidationHistoryEntry) -> ValidationHistoryItemDTO:
    return ValidationHistoryItemDTO(
        id=str(row.validation.id),
        project_id=str(row.project_id),
        project_name=row.project_name,
        stage_number=row.stage_number,
        decision=row.validation.decision,
        changes=row.validation.changes,
        validated_by=row.validated_by,
        validated_at=row.validation.validated_at,
    )


@router.get("/validations", response_model=ValidationHistoryResponseDTO)
async def list_validation_history(
    decision: Literal["approved", "rejected"] | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    use_case: ListValidationHistoryUseCase = Depends(get_list_validation_history_use_case),
):
    rows, total = await use_case.execute(
        current_user.id, decision=decision, page=page, page_size=page_size
    )
    return ValidationHistoryResponseDTO(
        items=[to_history_item(row) for row in rows],
        total=total,
        page=page,
        page_size=page_size,
    )
