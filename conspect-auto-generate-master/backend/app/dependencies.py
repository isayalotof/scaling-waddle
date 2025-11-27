"""Dependency injection for FastAPI."""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.database import get_db_manager
from app.models.note import NoteRepository
from app.models.user import User, UserRepository
from app.models.video import VideoRepository
from app.models.transcription import TranscriptionRepository
from app.services.llm_service import LLMService, NoteGenerationService
from app.services.note_service import NoteService
from app.services.auth_service import AuthService, PasswordManager, TokenManager
from app.services.storage_service import S3StorageService
from app.services.video_service import VideoProcessor
from app.services.transcription_service import TranscriptionService
from app.services.code_extraction_service import CodeExtractionService
from app.services.video_download_service import VideoDownloadService
from app.config import get_settings


security = HTTPBearer()


def get_note_service() -> NoteService:
    """
    Get NoteService instance with all dependencies.

    Returns:
        Configured NoteService instance
    """
    db_manager = get_db_manager()
    note_repository = NoteRepository(db_manager)
    llm_service = LLMService()
    generation_service = NoteGenerationService(llm_service)
    return NoteService(note_repository, generation_service)


def get_auth_service() -> AuthService:
    """
    Get AuthService instance with all dependencies.

    Returns:
        Configured AuthService instance
    """
    settings = get_settings()
    db_manager = get_db_manager()
    user_repository = UserRepository(db_manager)
    password_manager = PasswordManager()
    token_manager = TokenManager(settings.jwt_secret_key)
    return AuthService(user_repository, password_manager, token_manager)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service)
) -> User:
    """
    Get current authenticated user from JWT token.

    Args:
        credentials: HTTP Bearer token
        auth_service: AuthService instance

    Returns:
        Current user

    Raises:
        HTTPException: If token is invalid or user not found
    """
    token = credentials.credentials
    user = auth_service.get_user_from_token(token)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    
    return user


def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Get current admin user from JWT token.

    Args:
        current_user: Current authenticated user

    Returns:
        Admin user

    Raises:
        HTTPException: If user is not admin
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def get_user_repository() -> UserRepository:
    """Get UserRepository instance."""
    db_manager = get_db_manager()
    return UserRepository(db_manager)


def get_video_repository() -> VideoRepository:
    """Get VideoRepository instance."""
    db_manager = get_db_manager()
    return VideoRepository(db_manager)


def get_storage_service() -> S3StorageService:
    """Get S3StorageService instance."""
    settings = get_settings()
    return S3StorageService(
        endpoint=settings.minio_endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        bucket_name=settings.minio_bucket,
        secure=False
    )


def get_video_processor() -> VideoProcessor:
    """Get VideoProcessor instance."""
    return VideoProcessor()


# Singleton instance for TranscriptionService to reuse loaded Vosk model
_transcription_service: Optional[TranscriptionService] = None

def get_transcription_service() -> TranscriptionService:
    """Get TranscriptionService instance (singleton)."""
    global _transcription_service
    if _transcription_service is None:
        _transcription_service = TranscriptionService()
    return _transcription_service


def get_note_generation_service() -> NoteGenerationService:
    """Get NoteGenerationService instance."""
    llm_service = LLMService()
    return NoteGenerationService(llm_service)


def get_code_extraction_service() -> CodeExtractionService:
    """Get CodeExtractionService instance."""
    return CodeExtractionService()


def get_transcription_repository() -> TranscriptionRepository:
    """Get TranscriptionRepository instance."""
    db_manager = get_db_manager()
    return TranscriptionRepository(db_manager)


def get_llm_service() -> LLMService:
    """Get LLMService instance."""
    return LLMService()


def get_video_download_service() -> VideoDownloadService:
    """Get VideoDownloadService instance."""
    return VideoDownloadService()

