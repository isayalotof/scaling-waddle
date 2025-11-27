"""API эндпоинты для аутентификации."""

from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPBearer

from app.schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    TokenResponse,
    UserResponse
)
from app.dependencies import get_auth_service, get_current_user
from app.services.auth_service import AuthService
from app.models.user import User


router = APIRouter(prefix="/api/auth", tags=["authentication"])
security = HTTPBearer()


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED
)
async def register(
    request: UserRegisterRequest,
    auth_service: AuthService = Depends(get_auth_service)
) -> TokenResponse:
    """
    Регистрация нового пользователя и возврат токена доступа.

    Args:
        request: Запрос на регистрацию с email, username, password
        auth_service: Внедренный AuthService

    Returns:
        JWT токен доступа

    Raises:
        HTTPException: Если пользователь уже существует
    """
    try:
        user = auth_service.register_user(
            email=request.email,
            username=request.username,
            password=request.password
        )
        # Создать и вернуть токен доступа (так же как при входе)
        access_token = auth_service.create_user_token(user)
        return TokenResponse(access_token=access_token, token_type="bearer")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    request: UserLoginRequest,
    auth_service: AuthService = Depends(get_auth_service)
) -> TokenResponse:
    """
    Вход в систему и получение токена доступа.

    Args:
        request: Запрос на вход с email и password
        auth_service: Внедренный AuthService

    Returns:
        JWT токен доступа

    Raises:
        HTTPException: Если учетные данные неверны
    """
    user = auth_service.authenticate_user(
        email=request.email,
        password=request.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth_service.create_user_token(user)
    return TokenResponse(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Получить информацию о текущем аутентифицированном пользователе.

    Args:
        current_user: Внедренный текущий пользователь из токена

    Returns:
        Данные текущего пользователя
    """
    return UserResponse(**current_user.to_dict())


@router.post("/logout")
async def logout() -> dict:
    """
    Эндпоинт выхода из системы (клиент должен удалить токен).

    Returns:
        Сообщение об успешном выходе
    """
    return {"message": "Успешный выход из системы"}

