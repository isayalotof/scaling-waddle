"""API эндпоинты администратора для управления пользователями."""

from typing import Optional
from fastapi import APIRouter, HTTPException, status, Depends

from app.models.user import User, UserRepository
from app.dependencies import (
    get_current_admin,
    get_user_repository
)
from app.schemas.admin import (
    UserResponse,
    UserListResponse,
    UserUpdateRequest
)


router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get(
    "/users",
    response_model=UserListResponse
)
async def list_users(
    limit: Optional[int] = 100,
    current_admin: User = Depends(get_current_admin),
    user_repository: UserRepository = Depends(get_user_repository)
) -> UserListResponse:
    """
    Получить список всех пользователей.

    Args:
        limit: Максимальное количество пользователей для возврата
        current_admin: Текущий администратор
        user_repository: Репозиторий пользователей

    Returns:
        Список пользователей
    """
    users = user_repository.get_all(limit=limit)

    return UserListResponse(
        users=[
            UserResponse(
                id=user.id,
                email=user.email,
                username=user.username,
                is_active=user.is_active,
                is_admin=user.is_admin,
                created_at=user.created_at,
                updated_at=user.updated_at
            )
            for user in users
        ]
    )


@router.patch(
    "/users/{user_id}",
    response_model=UserResponse
)
async def update_user(
    user_id: int,
    request: UserUpdateRequest,
    current_admin: User = Depends(get_current_admin),
    user_repository: UserRepository = Depends(get_user_repository)
) -> UserResponse:
    """
    Обновить пользователя (можно обновить только is_active, нельзя изменить статус администратора).

    Args:
        user_id: ID пользователя для обновления
        request: Запрос на обновление
        current_admin: Текущий администратор
        user_repository: Репозиторий пользователей

    Returns:
        Обновленный пользователь

    Raises:
        HTTPException: Если пользователь не найден или попытка изменить администратора
    """
    user = user_repository.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )

    # Запретить деактивацию или изменение администраторов
    if user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нельзя изменять администраторов"
        )

    # Запретить изменение собственного аккаунта
    if user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нельзя изменять собственный аккаунт"
        )

    # Обновить пользователя
    if request.is_active is not None:
        user.is_active = request.is_active

    updated_user = user_repository.update(user)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Не удалось обновить пользователя"
        )

    return UserResponse(
        id=updated_user.id,
        email=updated_user.email,
        username=updated_user.username,
        is_active=updated_user.is_active,
        is_admin=updated_user.is_admin,
        created_at=updated_user.created_at,
        updated_at=updated_user.updated_at
    )


@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_user(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    user_repository: UserRepository = Depends(get_user_repository)
):
    """
    Удалить пользователя.

    Args:
        user_id: ID пользователя для удаления
        current_admin: Текущий администратор
        user_repository: Репозиторий пользователей

    Raises:
        HTTPException: Если пользователь не найден или попытка удалить администратора/себя
    """
    user = user_repository.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )

    # Запретить удаление администраторов
    if user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нельзя удалять администраторов"
        )

    # Запретить удаление собственного аккаунта
    if user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нельзя удалять собственный аккаунт"
        )

    user_repository.delete(user_id)

