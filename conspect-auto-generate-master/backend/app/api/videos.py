"""API эндпоинты для загрузки и обработки видео/аудио."""

import os
import sys
import uuid
import tempfile
import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import List
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status, Depends, BackgroundTasks

logger = logging.getLogger(__name__)

# Обеспечить немедленную запись логов
def log_info(msg):
    print(f"[INFO] {msg}", file=sys.stdout, flush=True)
    logger.info(msg)

def log_error(msg):
    print(f"[ERROR] {msg}", file=sys.stderr, flush=True)
    logger.error(msg)

from app.schemas.video import (
    VideoUploadResponse,
    VideoStatusResponse,
    VideoResultResponse,
    VideoListResponse
)
from app.dependencies import (
    get_current_user,
    get_video_repository,
    get_storage_service,
    get_video_processor,
    get_transcription_service,
    get_note_generation_service,
    get_code_extraction_service
)
from app.models.user import User
from app.models.video import Video, VideoRepository
from app.services.storage_service import S3StorageService
from app.services.video_service import VideoProcessor
from app.services.transcription_service import TranscriptionService
from app.services.llm_service import NoteGenerationService
from app.services.code_extraction_service import CodeExtractionService
from app.config import get_settings


router = APIRouter(prefix="/api/videos", tags=["videos"])


def process_video_task(
    video_id: int,
    temp_file_path: str,
    manual_code: str,
    topic: str,
    video_repository: VideoRepository,
    storage_service: S3StorageService,
    video_processor: VideoProcessor,
    transcription_service: TranscriptionService,
    note_generation_service: NoteGenerationService,
    code_extraction_service: CodeExtractionService
):
    """
    Фоновая задача для обработки загруженного видео/аудио.

    Args:
        video_id: ID видео
        temp_file_path: Путь к временному файлу
        manual_code: Вручную введенный код
        topic: Тема лекции
        video_repository: Экземпляр VideoRepository
        storage_service: Экземпляр S3StorageService
        video_processor: Экземпляр VideoProcessor
        transcription_service: Экземпляр TranscriptionService
        note_generation_service: Экземпляр NoteGenerationService
        code_extraction_service: Экземпляр CodeExtractionService
    """
    video = None
    temp_audio_path = None
    
    try:
        print(f"[PROCESS] Starting video processing for video_id={video_id}", flush=True)
        log_info(f"Starting video processing for video_id={video_id}")
        
        # Получить видео из базы данных
        video = video_repository.get_by_id(video_id)
        if not video:
            log_error(f"Видео {video_id} не найдено в базе данных")
            return

        # Обновить статус на обработку
        log_info(f"Обновление статуса видео {video_id} на обработку")
        video.status = "processing"
        video_repository.update(video)

        # Определить, является ли файл аудио или видео, и обработать соответственно
        is_audio = video_processor.is_audio_file(temp_file_path)
        
        if is_audio:
            # Преобразовать аудио в формат WAV для Vosk
            log_info(f"Преобразование аудио файла {temp_file_path} в формат WAV")
            temp_audio_path = temp_file_path.rsplit('.', 1)[0] + '.wav'
            video_processor.convert_audio_to_wav(temp_file_path, temp_audio_path)
            log_info(f"Аудио преобразовано в {temp_audio_path}")
        else:
            # Извлечь аудио из видео
            log_info(f"Извлечение аудио из видео {temp_file_path}")
            temp_audio_path = temp_file_path.rsplit('.', 1)[0] + '.wav'
            video_processor.extract_audio(temp_file_path, temp_audio_path)
            log_info(f"Аудио извлечено в {temp_audio_path}")

        # Транскрибировать аудио
        log_info(f"Начало транскрибации...")
        transcription = transcription_service.transcribe_audio(temp_audio_path)
        log_info(f"Транскрибация завершена: {len(transcription)} символов")
        
        # Извлечь код из транскрипции
        auto_code = code_extraction_service.extract_and_format_code(transcription)
        
        # Объединить ручной код (если предоставлен) с автоматически извлеченным кодом
        if manual_code and manual_code.strip():
            if auto_code and auto_code.strip():
                code = f"{manual_code.strip()}\n\n# Автоматически извлеченный код:\n{auto_code}"
            else:
                code = manual_code.strip()
        else:
            code = auto_code

        # Сгенерировать конспект
        generated_note = note_generation_service.generate_professional_note(
            transcription=transcription,
            code=code,
            title=video.title,
            topic=topic if topic else None
        )

        # Обновить видео с результатами
        video.transcription = transcription
        video.code = code
        video.generated_note = generated_note
        video.status = "completed"
        video_repository.update(video)

    except Exception as e:
        # Обновить видео с ошибкой
        log_error(f"Ошибка обработки видео {video_id}: {e}")
        import traceback
        log_error(traceback.format_exc())
        if video:
            video.status = "failed"
            video.error_message = str(e)
            video_repository.update(video)

    finally:
        # Очистить временные файлы
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        if temp_audio_path and os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)


@router.post(
    "/upload",
    response_model=VideoUploadResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(None),
    topic: str = Form(None),
    manual_code: str = Form(None),
    current_user: User = Depends(get_current_user),
    video_repository: VideoRepository = Depends(get_video_repository),
    storage_service: S3StorageService = Depends(get_storage_service),
    video_processor: VideoProcessor = Depends(get_video_processor),
    transcription_service: TranscriptionService = Depends(get_transcription_service),
    note_generation_service: NoteGenerationService = Depends(get_note_generation_service),
    code_extraction_service: CodeExtractionService = Depends(get_code_extraction_service)
) -> VideoUploadResponse:
    """
    Загрузить видео/аудио файл для обработки.

    Args:
        background_tasks: Фоновые задачи FastAPI
        file: Загруженный видео/аудио файл
        title: Необязательное название видео
        topic: Необязательная тема лекции
        manual_code: Необязательный код, введенный вручную
        current_user: Аутентифицированный пользователь
        video_repository: Экземпляр VideoRepository
        storage_service: Экземпляр S3StorageService
        video_processor: Экземпляр VideoProcessor
        transcription_service: Экземпляр TranscriptionService
        note_generation_service: Экземпляр NoteGenerationService
        code_extraction_service: Экземпляр CodeExtractionService

    Returns:
        Подтверждение загрузки видео

    Raises:
        HTTPException: Если загрузка не удалась
    """
    print(f"[UPLOAD] Upload video request received: filename={file.filename}, title={title}", flush=True)
    log_info(f"Upload video request received: filename={file.filename}, title={title}")
    settings = get_settings()

    # Проверить расширение файла
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.allowed_file_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Недопустимый тип файла. Разрешенные: {', '.join(settings.allowed_file_extensions)}"
        )

    try:
        # Сохранить во временный файл
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=file_ext)
        temp_file_path = temp_file.name
        
        content = await file.read()
        temp_file.write(content)
        temp_file.close()

        # Получить информацию о файле (работает для видео и аудио)
        try:
            file_info = video_processor.get_video_info(temp_file_path)
        except Exception as e:
            log_info(f"Не удалось получить информацию о файле, используются значения по умолчанию: {e}")
            file_info = {}
        
        # Сгенерировать ключ S3
        s3_key = f"videos/{current_user.id}/{uuid.uuid4()}{file_ext}"

        # Загрузить в S3
        with open(temp_file_path, 'rb') as f:
            storage_service.upload_file(
                file_data=f,
                object_name=s3_key,
                content_type=file.content_type or "video/mp4",
                file_size=len(content)
            )

        # Создать запись о видео
        video = Video(
            user_id=current_user.id,
            title=title or None,  # Сохранить None если пустая строка
            filename=file.filename,
            s3_key=s3_key,
            file_size=len(content),
            duration=file_info.get('duration') if file_info else None,
            status="pending"
        )
        created_video = video_repository.create(video)

        # Запланировать фоновую обработку в пуле потоков, чтобы не блокировать event loop
        # Загрузка модели Vosk является CPU-интенсивной и синхронной, поэтому должна выполняться в отдельном потоке
        async def run_in_thread():
            loop = asyncio.get_event_loop()
            executor = ThreadPoolExecutor(max_workers=1)
            try:
                await loop.run_in_executor(
                    executor,
                    process_video_task,
                    created_video.id,
                    temp_file_path,
                    manual_code or "",  # Передать ручной код в фоновую задачу
                    topic or "",  # Передать тему в фоновую задачу
                    video_repository,
                    storage_service,
                    video_processor,
                    transcription_service,
                    note_generation_service,
                    code_extraction_service
                )
            finally:
                executor.shutdown(wait=False)
        
        log_info(f"Scheduling background task for video_id={created_video.id}")
        background_tasks.add_task(run_in_thread)
        log_info(f"Background task scheduled for video_id={created_video.id}")

        return VideoUploadResponse(
            id=created_video.id,
            filename=created_video.filename,
            status=created_video.status,
            created_at=created_video.created_at
        )

    except Exception as e:
        # Очистить при ошибке
        if 'temp_file_path' in locals() and os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка загрузки: {str(e)}"
        )


@router.get("/{video_id}/status", response_model=VideoStatusResponse)
async def get_video_status(
    video_id: int,
    current_user: User = Depends(get_current_user),
    video_repository: VideoRepository = Depends(get_video_repository)
) -> VideoStatusResponse:
    """
    Получить статус обработки видео.

    Args:
        video_id: ID видео
        current_user: Аутентифицированный пользователь
        video_repository: Экземпляр VideoRepository

    Returns:
        Статус обработки видео

    Raises:
        HTTPException: Если видео не найдено или нет доступа
    """
    video = video_repository.get_by_id(video_id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Видео не найдено"
        )
    
    if video.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет доступа к этому видео"
        )

    return VideoStatusResponse(**video.to_dict())


@router.get("/{video_id}", response_model=VideoResultResponse)
async def get_video_result(
    video_id: int,
    current_user: User = Depends(get_current_user),
    video_repository: VideoRepository = Depends(get_video_repository)
) -> VideoResultResponse:
    """
    Получить полный результат обработки видео.

    Args:
        video_id: ID видео
        current_user: Аутентифицированный пользователь
        video_repository: Экземпляр VideoRepository

    Returns:
        Полный результат обработки видео

    Raises:
        HTTPException: Если видео не найдено, нет доступа или обработка не завершена
    """
    video = video_repository.get_by_id(video_id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Видео не найдено"
        )
    
    if video.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет доступа к этому видео"
        )

    return VideoResultResponse(**video.to_dict())


@router.get("/", response_model=List[VideoListResponse])
async def list_videos(
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    video_repository: VideoRepository = Depends(get_video_repository)
) -> List[VideoListResponse]:
    """
    Получить список видео пользователя.

    Args:
        limit: Максимальное количество видео
        offset: Смещение для пагинации
        current_user: Аутентифицированный пользователь
        video_repository: Экземпляр VideoRepository

    Returns:
        Список видео пользователя
    """
    videos = video_repository.get_by_user(
        user_id=current_user.id,
        limit=limit,
        offset=offset
    )
    
    return [
        VideoListResponse(
            id=v.id,
            title=v.title,
            filename=v.filename,
            status=v.status,
            duration=v.duration,
            error_message=v.error_message,
            generated_note=v.generated_note,
            created_at=v.created_at
        )
        for v in videos
    ]


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    video_repository: VideoRepository = Depends(get_video_repository),
    storage_service: S3StorageService = Depends(get_storage_service)
) -> None:
    """
    Удалить видео.

    Args:
        video_id: ID видео
        current_user: Аутентифицированный пользователь
        video_repository: Экземпляр VideoRepository
        storage_service: Экземпляр S3StorageService

    Raises:
        HTTPException: Если видео не найдено или нет доступа
    """
    video = video_repository.get_by_id(video_id)
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Видео не найдено"
        )
    
    if video.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет прав на удаление этого видео"
        )

    # Удалить из S3
    try:
        storage_service.delete_file(video.s3_key)
    except Exception as e:
        print(f"Не удалось удалить файл из S3: {e}")

    # Удалить из базы данных
    video_repository.delete(video_id)

