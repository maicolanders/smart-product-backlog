from fastapi import APIRouter, Depends, HTTPException, status

from src.application.dtos.auth import (
    LoginRequestDTO,
    RegisterRequestDTO,
    TokenResponseDTO,
    UserResponseDTO,
)
from src.application.use_cases.login_user import LoginUserUseCase
from src.application.use_cases.register_user import RegisterUserUseCase
from src.domain.exceptions import InvalidCredentialsException, UserAlreadyExistsException
from src.domain.models.user import User
from src.infrastructure.security.jwt_service import create_access_token
from src.presentation.dependencies import (
    get_current_user,
    get_login_use_case,
    get_register_use_case,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


def _to_user_response(user: User) -> UserResponseDTO:
    return UserResponseDTO(
        id=str(user.id),
        first_name=user.first_name,
        last_name=user.last_name,
        email=user.email,
        role=user.role,
    )


@router.post("/register", response_model=UserResponseDTO, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequestDTO,
    use_case: RegisterUserUseCase = Depends(get_register_use_case),
):
    try:
        user = await use_case.execute(
            first_name=payload.first_name,
            last_name=payload.last_name,
            email=payload.email,
            password=payload.password,
        )
    except UserAlreadyExistsException as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc

    return _to_user_response(user)


@router.post("/login", response_model=TokenResponseDTO)
async def login(
    payload: LoginRequestDTO,
    use_case: LoginUserUseCase = Depends(get_login_use_case),
):
    try:
        user = await use_case.execute(email=payload.email, password=payload.password)
    except InvalidCredentialsException as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    access_token = create_access_token(subject=str(user.id))
    return TokenResponseDTO(access_token=access_token, user=_to_user_response(user))


@router.get("/me", response_model=UserResponseDTO)
async def me(current_user: User = Depends(get_current_user)):
    return _to_user_response(current_user)
