"""API эндпоинты для операций с конспектами."""

from typing import List
from fastapi import APIRouter, HTTPException, status, Depends

from app.schemas.note import (
    NoteCreateRequest,
    NoteResponse,
    NoteGenerateResponse,
    ErrorResponse
)
from app.services.note_service import NoteService
from app.dependencies import get_note_service


router = APIRouter(prefix="/api/notes", tags=["notes"])


@router.post(
    "/",
    response_model=NoteGenerateResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def create_note(
    request: NoteCreateRequest,
    note_service: NoteService = Depends(get_note_service)
) -> NoteGenerateResponse:
    """
    Создать новый конспект лекции и сгенерировать Markdown содержимое.

    Args:
        request: Запрос на создание конспекта с транскрипцией и кодом
        note_service: Внедренный NoteService

    Returns:
        Сгенерированный конспект с ID и Markdown содержимым

    Raises:
        HTTPException: Если валидация не прошла или произошла ошибка генерации
    """
    try:
        note = note_service.create_and_generate_note(
            transcription=request.transcription,
            code=request.code,
            title=request.title
        )

        return NoteGenerateResponse(
            id=note.id,
            generated_note=note.generated_note,
            created_at=note.created_at
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Не удалось сгенерировать конспект: {str(e)}"
        )


@router.get(
    "/{note_id}",
    response_model=NoteResponse,
    responses={404: {"model": ErrorResponse}}
)
async def get_note(
    note_id: int,
    note_service: NoteService = Depends(get_note_service)
) -> NoteResponse:
    """
    Получить конспект по ID.

    Args:
        note_id: ID конспекта
        note_service: Внедренный NoteService

    Returns:
        Данные конспекта

    Raises:
        HTTPException: Если конспект не найден
    """
    note = note_service.get_note(note_id)
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Конспект с ID {note_id} не найден"
        )

    return NoteResponse(**note.to_dict())


@router.get("/", response_model=List[NoteResponse])
async def list_notes(
    limit: int = 100,
    offset: int = 0,
    note_service: NoteService = Depends(get_note_service)
) -> List[NoteResponse]:
    """
    Получить список всех конспектов с пагинацией.

    Args:
        limit: Максимальное количество конспектов для возврата
        offset: Количество конспектов для пропуска
        note_service: Внедренный NoteService

    Returns:
        Список конспектов
    """
    notes = note_service.list_notes(limit=limit, offset=offset)
    return [NoteResponse(**note.to_dict()) for note in notes]


@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": ErrorResponse}}
)
async def delete_note(
    note_id: int,
    note_service: NoteService = Depends(get_note_service)
) -> None:
    """
    Удалить конспект по ID.

    Args:
        note_id: ID конспекта
        note_service: Внедренный NoteService

    Raises:
        HTTPException: Если конспект не найден
    """
    # Проверить, существует ли конспект
    note = note_service.get_note(note_id)
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Конспект с ID {note_id} не найден"
        )

    note_service.delete_note(note_id)


@router.post(
    "/{note_id}/regenerate",
    response_model=NoteGenerateResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def regenerate_note(
    note_id: int,
    note_service: NoteService = Depends(get_note_service)
) -> NoteGenerateResponse:
    """
    Перегенерировать Markdown содержимое для существующего конспекта.

    Args:
        note_id: ID конспекта
        note_service: Внедренный NoteService

    Returns:
        Обновленный конспект с новым сгенерированным содержимым

    Raises:
        HTTPException: Если конспект не найден или генерация не удалась
    """
    try:
        note = note_service.regenerate_note(note_id)
        if not note:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Конспект с ID {note_id} не найден"
            )

        return NoteGenerateResponse(
            id=note.id,
            generated_note=note.generated_note,
            created_at=note.created_at
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Не удалось перегенерировать конспект: {str(e)}"
        )

