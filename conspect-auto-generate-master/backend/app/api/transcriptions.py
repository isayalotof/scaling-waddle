"""API эндпоинты для работы с транскрипциями."""

import os
import sys
import uuid
import tempfile
import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import List
from urllib.parse import urlparse
from fastapi import (
    APIRouter, UploadFile, File, Form, HTTPException,
    status, Depends, BackgroundTasks
)

from app.schemas.transcription import (
    TranscriptionUploadResponse,
    TranscriptionUploadFromURLRequest,
    TranscriptionResponse,
    TranscriptionStatusResponse,
    TranscriptionListResponse,
    QuestionRequest,
    QuestionResponse,
)
from app.dependencies import (
    get_current_user,
    get_transcription_repository,
    get_storage_service,
    get_video_processor,
    get_transcription_service,
    get_llm_service,
    get_video_download_service
)
from app.models.user import User
from app.models.transcription import Transcription, TranscriptionRepository
from app.services.storage_service import S3StorageService
from app.services.video_service import VideoProcessor
from app.services.transcription_service import TranscriptionService
from app.services.llm_service import LLMService
from app.services.video_download_service import VideoDownloadService
from app.config import get_settings

logger = logging.getLogger(__name__)


# Обеспечить немедленную запись логов
def log_info(msg):
    """Log info message."""
    print(f"[INFO] {msg}", file=sys.stdout, flush=True)
    logger.info(msg)


def log_error(msg):
    """Log error message."""
    print(f"[ERROR] {msg}", file=sys.stderr, flush=True)
    logger.error(msg)


router = APIRouter(prefix="/api/transcriptions", tags=["transcriptions"])


def process_transcription_task(
    transcription_id: int,
    temp_file_path: str,
    extraction_info: str,
    transcription_repository: TranscriptionRepository,
    storage_service: S3StorageService,
    video_processor: VideoProcessor,
    transcription_service: TranscriptionService,
    llm_service: LLMService
):
    """
    Фоновая задача для обработки загруженного видео/аудио и создания транскрипции.

    Args:
        transcription_id: ID транскрипции
        temp_file_path: Путь к временному файлу
        extraction_info: Информация о том, что нужно извлечь
        transcription_repository: Экземпляр TranscriptionRepository
        storage_service: Экземпляр S3StorageService
        video_processor: Экземпляр VideoProcessor
        transcription_service: Экземпляр TranscriptionService
        llm_service: Экземпляр LLMService
    """
    transcription = None
    temp_audio_path = None
    
    try:
        print(f"[PROCESS] Starting transcription processing for transcription_id={transcription_id}", flush=True)
        log_info(f"Starting transcription processing for transcription_id={transcription_id}")
        
        # Получить транскрипцию из базы данных
        transcription = transcription_repository.get_by_id(transcription_id)
        if not transcription:
            log_error(f"Транскрипция {transcription_id} не найдена в базе данных")
            return

        # Обновить статус на обработку
        log_info(f"Обновление статуса транскрипции {transcription_id} на обработку")
        transcription.status = "processing"
        transcription_repository.update(transcription)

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
        raw_transcription = transcription_service.transcribe_audio(temp_audio_path)
        log_info(f"Транскрибация завершена: {len(raw_transcription)} символов")
        
        # Обработать транскрипцию через LLM
        log_info(f"Обработка транскрипции через LLM...")
        processed_transcription = llm_service.process_transcription(
            raw_transcription=raw_transcription,
            extraction_info=extraction_info if extraction_info else None
        )
        log_info(f"Транскрипция обработана: {len(processed_transcription)} символов")

        # Обновить транскрипцию с результатами
        transcription.raw_transcription = raw_transcription
        transcription.processed_transcription = processed_transcription
        transcription.status = "completed"
        transcription_repository.update(transcription)

    except Exception as e:
        # Обновить транскрипцию с ошибкой
        log_error(f"Ошибка обработки транскрипции {transcription_id}: {e}")
        import traceback
        log_error(traceback.format_exc())
        if transcription:
            transcription.status = "failed"
            transcription.error_message = str(e)
            transcription_repository.update(transcription)

    finally:
        # Очистить временные файлы
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        if temp_audio_path and os.path.exists(temp_audio_path):
            os.remove(temp_audio_path)


@router.post(
    "/upload",
    response_model=TranscriptionUploadResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_transcription(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(None),
    extraction_info: str = Form(None),
    current_user: User = Depends(get_current_user),
    transcription_repository: TranscriptionRepository = Depends(get_transcription_repository),
    storage_service: S3StorageService = Depends(get_storage_service),
    video_processor: VideoProcessor = Depends(get_video_processor),
    transcription_service: TranscriptionService = Depends(get_transcription_service),
    llm_service: LLMService = Depends(get_llm_service)
) -> TranscriptionUploadResponse:
    """
    Загрузить видео/аудио файл для создания транскрипции.

    Args:
        background_tasks: Фоновые задачи FastAPI
        file: Загруженный видео/аудио файл
        title: Необязательное название транскрипции
        extraction_info: Необязательная информация о том, что нужно извлечь
        current_user: Аутентифицированный пользователь
        transcription_repository: Экземпляр TranscriptionRepository
        storage_service: Экземпляр S3StorageService
        video_processor: Экземпляр VideoProcessor
        transcription_service: Экземпляр TranscriptionService
        llm_service: Экземпляр LLMService

    Returns:
        Подтверждение загрузки с ID транскрипции

    Raises:
        HTTPException: Если загрузка не удалась
    """
    print(f"[UPLOAD] Upload transcription request received: filename={file.filename}, title={title}", flush=True)
    log_info(f"Upload transcription request received: filename={file.filename}, title={title}")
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

        # Получить информацию о файле
        try:
            file_info = video_processor.get_video_info(temp_file_path)
        except Exception as e:
            log_info(f"Не удалось получить информацию о файле, используются значения по умолчанию: {e}")
            file_info = {}
        
        # Сгенерировать ключ S3
        s3_key = f"transcriptions/{current_user.id}/{uuid.uuid4()}{file_ext}"

        # Загрузить в S3
        with open(temp_file_path, 'rb') as f:
            storage_service.upload_file(
                file_data=f,
                object_name=s3_key,
                content_type=file.content_type or "video/mp4",
                file_size=len(content)
            )

        # Создать запись о транскрипции
        transcription = Transcription(
            user_id=current_user.id,
            title=title or None,
            filename=file.filename,
            s3_key=s3_key,
            file_size=len(content),
            duration=int(file_info.get('duration')) if file_info.get('duration') else None,
            extraction_info=extraction_info or None,
            status="pending"
        )
        created_transcription = transcription_repository.create(transcription)

        # Запланировать фоновую обработку
        async def run_in_thread():
            loop = asyncio.get_event_loop()
            executor = ThreadPoolExecutor(max_workers=1)
            try:
                await loop.run_in_executor(
                    executor,
                    process_transcription_task,
                    created_transcription.id,
                    temp_file_path,
                    extraction_info or "",
                    transcription_repository,
                    storage_service,
                    video_processor,
                    transcription_service,
                    llm_service
                )
            finally:
                executor.shutdown(wait=False)
        
        log_info(f"Scheduling background task for transcription_id={created_transcription.id}")
        background_tasks.add_task(run_in_thread)
        log_info(f"Background task scheduled for transcription_id={created_transcription.id}")

        return TranscriptionUploadResponse(
            id=created_transcription.id,
            filename=created_transcription.filename,
            status=created_transcription.status,
            created_at=created_transcription.created_at
        )

    except Exception as e:
        # Очистить при ошибке
        if 'temp_file_path' in locals() and os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка загрузки: {str(e)}"
        )


@router.post(
    "/upload-from-url",
    response_model=TranscriptionUploadResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_transcription_from_url(
    background_tasks: BackgroundTasks,
    request: TranscriptionUploadFromURLRequest,
    current_user: User = Depends(get_current_user),
    transcription_repository: TranscriptionRepository = Depends(get_transcription_repository),
    storage_service: S3StorageService = Depends(get_storage_service),
    video_processor: VideoProcessor = Depends(get_video_processor),
    transcription_service: TranscriptionService = Depends(get_transcription_service),
    llm_service: LLMService = Depends(get_llm_service),
    video_download_service: VideoDownloadService = Depends(get_video_download_service)
) -> TranscriptionUploadResponse:
    """
    Загрузить видео по URL для создания транскрипции.

    Поддерживаемые источники:
    - YouTube (youtube.com, youtu.be)
    - Google Drive (drive.google.com)
    - Прямые ссылки на видео/аудио файлы

    Args:
        background_tasks: Фоновые задачи FastAPI
        request: Запрос с URL и метаданными
        current_user: Аутентифицированный пользователь
        transcription_repository: Экземпляр TranscriptionRepository
        storage_service: Экземпляр S3StorageService
        video_processor: Экземпляр VideoProcessor
        transcription_service: Экземпляр TranscriptionService
        llm_service: Экземпляр LLMService
        video_download_service: Экземпляр VideoDownloadService

    Returns:
        Подтверждение загрузки с ID транскрипции

    Raises:
        HTTPException: Если загрузка не удалась
    """
    print(f"[UPLOAD_URL] Upload from URL request: url={request.url}, title={request.title}", flush=True)
    log_info(f"Upload from URL request: url={request.url}, title={request.title}")

    temp_file_path = None

    try:
        # Определить источник и скачать видео
        log_info(f"Определение источника видео: {request.url}")
        file_path, source_type = (
            video_download_service.download_video(request.url)
        )
        temp_file_path = file_path
        log_info(
            f"Видео скачано из {source_type}: {file_path}"
        )

        # Получить информацию о файле
        try:
            file_info = video_processor.get_video_info(temp_file_path)
        except Exception as e:
            log_info(f"Не удалось получить информацию о файле: {e}")
            file_info = {}

        # Определить расширение файла
        file_ext = os.path.splitext(temp_file_path)[1] or '.mp4'
        file_size = os.path.getsize(temp_file_path)

        # Генерировать имя файла
        if source_type == 'youtube':
            filename = f"youtube_video{file_ext}"
        elif source_type == 'google_drive':
            filename = f"gdrive_video{file_ext}"
        else:
            parsed_url = urlparse(request.url)
            filename = os.path.basename(parsed_url.path) or f"video{file_ext}"

        # Сгенерировать ключ S3
        s3_key = f"transcriptions/{current_user.id}/{uuid.uuid4()}{file_ext}"

        # Загрузить в S3
        with open(temp_file_path, 'rb') as f:
            storage_service.upload_file(
                file_data=f,
                object_name=s3_key,
                content_type="video/mp4",
                file_size=file_size
            )

        # Создать запись о транскрипции
        transcription = Transcription(
            user_id=current_user.id,
            title=request.title or filename,
            filename=filename,
            s3_key=s3_key,
            file_size=file_size,
            duration=int(file_info.get('duration')) if file_info.get('duration') else None,
            extraction_info=request.extraction_info or None,
            status="pending"
        )
        created_transcription = transcription_repository.create(transcription)

        # Запланировать фоновую обработку
        async def run_in_thread():
            loop = asyncio.get_event_loop()
            executor = ThreadPoolExecutor(max_workers=1)
            try:
                await loop.run_in_executor(
                    executor,
                    process_transcription_task,
                    created_transcription.id,
                    temp_file_path,
                    request.extraction_info or "",
                    transcription_repository,
                    storage_service,
                    video_processor,
                    transcription_service,
                    llm_service
                )
            finally:
                executor.shutdown(wait=False)

        log_info(f"Scheduling background task for transcription_id={created_transcription.id}")
        background_tasks.add_task(run_in_thread)
        log_info(f"Background task scheduled for transcription_id={created_transcription.id}")

        return TranscriptionUploadResponse(
            id=created_transcription.id,
            filename=created_transcription.filename,
            status=created_transcription.status,
            created_at=created_transcription.created_at
        )

    except Exception as e:
        # Очистить при ошибке
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        log_error(f"Ошибка загрузки по URL: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка загрузки по URL: {str(e)}"
        )


@router.get("/{transcription_id}", response_model=TranscriptionResponse)
async def get_transcription(
    transcription_id: int,
    current_user: User = Depends(get_current_user),
    transcription_repository: TranscriptionRepository = Depends(get_transcription_repository)
) -> TranscriptionResponse:
    """
    Получить транскрипцию по ID.

    Args:
        transcription_id: ID транскрипции
        current_user: Аутентифицированный пользователь
        transcription_repository: Экземпляр TranscriptionRepository

    Returns:
        Полная информация о транскрипции

    Raises:
        HTTPException: Если транскрипция не найдена или нет доступа
    """
    transcription = transcription_repository.get_by_id(transcription_id)
    
    if not transcription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Транскрипция не найдена"
        )
    
    if transcription.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет доступа к этой транскрипции"
        )

    return TranscriptionResponse(**transcription.to_dict())


@router.get("/{transcription_id}/status", response_model=TranscriptionStatusResponse)
async def get_transcription_status(
    transcription_id: int,
    current_user: User = Depends(get_current_user),
    transcription_repository: TranscriptionRepository = Depends(get_transcription_repository)
) -> TranscriptionStatusResponse:
    """
    Получить статус обработки транскрипции.

    Args:
        transcription_id: ID транскрипции
        current_user: Аутентифицированный пользователь
        transcription_repository: Экземпляр TranscriptionRepository

    Returns:
        Статус обработки транскрипции

    Raises:
        HTTPException: Если транскрипция не найдена или нет доступа
    """
    transcription = transcription_repository.get_by_id(transcription_id)
    
    if not transcription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Транскрипция не найдена"
        )
    
    if transcription.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет доступа к этой транскрипции"
        )

    return TranscriptionStatusResponse(**transcription.to_dict())


@router.post("/{transcription_id}/ask", response_model=QuestionResponse)
async def ask_question(
    transcription_id: int,
    question_request: QuestionRequest,
    current_user: User = Depends(get_current_user),
    transcription_repository: TranscriptionRepository = Depends(get_transcription_repository),
    llm_service: LLMService = Depends(get_llm_service)
) -> QuestionResponse:
    """
    Задать вопрос по транскрипции.

    Args:
        transcription_id: ID транскрипции
        question_request: Запрос с вопросом
        current_user: Аутентифицированный пользователь
        transcription_repository: Экземпляр TranscriptionRepository
        llm_service: Экземпляр LLMService

    Returns:
        Ответ на вопрос

    Raises:
        HTTPException: Если транскрипция не найдена, нет доступа или обработка не завершена
    """
    transcription = transcription_repository.get_by_id(transcription_id)
    
    if not transcription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Транскрипция не найдена"
        )
    
    if transcription.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет доступа к этой транскрипции"
        )

    if transcription.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Транскрипция еще не обработана. Текущий статус: {transcription.status}"
        )

    if not transcription.processed_transcription:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Обработанная транскрипция отсутствует"
        )

    try:
        # Получить ответ на вопрос
        answer = llm_service.answer_question(
            transcription=transcription.processed_transcription,
            question=question_request.question
        )

        return QuestionResponse(
            answer=answer,
            transcription_id=transcription_id
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при генерации ответа: {str(e)}"
        )


@router.get("/", response_model=List[TranscriptionListResponse])
async def list_transcriptions(
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    transcription_repository: TranscriptionRepository = Depends(get_transcription_repository)
) -> List[TranscriptionListResponse]:
    """
    Получить список транскрипций пользователя.

    Args:
        limit: Максимальное количество транскрипций
        offset: Смещение для пагинации
        current_user: Аутентифицированный пользователь
        transcription_repository: Экземпляр TranscriptionRepository

    Returns:
        Список транскрипций пользователя
    """
    transcriptions = transcription_repository.get_by_user(
        user_id=current_user.id,
        limit=limit,
        offset=offset
    )
    
    return [
        TranscriptionListResponse(
            id=t.id,
            title=t.title,
            filename=t.filename,
            status=t.status,
            duration=t.duration,
            processed_transcription=t.processed_transcription[:500] + "..." if t.processed_transcription and len(t.processed_transcription) > 500 else t.processed_transcription,
            created_at=t.created_at
        )
        for t in transcriptions
    ]


@router.delete("/{transcription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transcription(
    transcription_id: int,
    current_user: User = Depends(get_current_user),
    transcription_repository: TranscriptionRepository = Depends(get_transcription_repository),
    storage_service: S3StorageService = Depends(get_storage_service)
) -> None:
    """
    Удалить транскрипцию.

    Args:
        transcription_id: ID транскрипции
        current_user: Аутентифицированный пользователь
        transcription_repository: Экземпляр TranscriptionRepository
        storage_service: Экземпляр S3StorageService

    Raises:
        HTTPException: Если транскрипция не найдена или нет доступа
    """
    transcription = transcription_repository.get_by_id(transcription_id)
    
    if not transcription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Транскрипция не найдена"
        )
    
    if transcription.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет прав на удаление этой транскрипции"
        )

    # Удалить из S3
    try:
        storage_service.delete_file(transcription.s3_key)
    except Exception as e:
        print(f"Не удалось удалить файл из S3: {e}")

    # Удалить из базы данных
    transcription_repository.delete(transcription_id)

