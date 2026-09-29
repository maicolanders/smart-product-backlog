from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.application.dtos.user import UserSearchResponseDTO
from src.application.use_cases.search_user_by_email import SearchUserByEmailUseCase
from src.domain.models.user import User
from src.presentation.dependencies import get_current_user, get_search_user_by_email_use_case

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/search", response_model=UserSearchResponseDTO)
async def search_user(
    email: str = Query(..., min_length=3),
    current_user: User = Depends(get_current_user),
    use_case: SearchUserByEmailUseCase = Depends(get_search_user_by_email_use_case),
):
    user = await use_case.execute(email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe ninguna cuenta registrada con el correo {email}",
        )

    return UserSearchResponseDTO(
        id=str(user.id),
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
    )
