"""Эндпоинты для проверки состояния сервиса."""

from fastapi import APIRouter, status
from pydantic import BaseModel


router = APIRouter(prefix="/api", tags=["health"])


class HealthResponse(BaseModel):
    """Ответ проверки состояния сервиса."""
    status: str
    service: str


@router.get("/health", response_model=HealthResponse, status_code=status.HTTP_200_OK)
async def health_check() -> HealthResponse:
    """
    Эндпоинт для проверки состояния сервиса.

    Returns:
        Состояние сервиса
    """
    return HealthResponse(status="healthy", service="isay")

