"""Transcription model and database operations."""

from typing import Optional, List, Dict, Any
from datetime import datetime
import json

from app.database import DatabaseManager


class Transcription:
    """Transcription entity representing a processed transcription."""

    def __init__(
        self,
        id: Optional[int] = None,
        user_id: int = 0,
        title: Optional[str] = None,
        filename: str = "",
        s3_key: str = "",
        file_size: int = 0,
        duration: Optional[int] = None,
        raw_transcription: Optional[str] = None,
        processed_transcription: Optional[str] = None,
        extraction_info: Optional[str] = None,  # JSON string
        status: str = "pending",  # pending, processing, completed, failed
        error_message: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        """
        Initialize Transcription instance.

        Args:
            id: Transcription ID
            user_id: Owner user ID
            title: Transcription title
            filename: Original filename
            s3_key: S3 storage key
            file_size: File size in bytes
            duration: Duration in seconds
            raw_transcription: Raw transcription from Vosk
            processed_transcription: Processed transcription from LLM
            extraction_info: JSON string with extraction info
            status: Processing status
            error_message: Error message if failed
            created_at: Creation timestamp
            updated_at: Last update timestamp
        """
        self.id = id
        self.user_id = user_id
        self.title = title
        self.filename = filename
        self.s3_key = s3_key
        self.file_size = file_size
        self.duration = duration
        self.raw_transcription = raw_transcription
        self.processed_transcription = processed_transcription
        self.extraction_info = extraction_info
        self.status = status
        self.error_message = error_message
        self.created_at = created_at
        self.updated_at = updated_at

    def get_extraction_info_dict(self) -> Optional[Dict[str, Any]]:
        """
        Get extraction info as dictionary.

        Returns:
            Dictionary with extraction info or None
        """
        if not self.extraction_info:
            return None
        try:
            return json.loads(self.extraction_info)
        except (json.JSONDecodeError, TypeError):
            return None

    def set_extraction_info_dict(self, info: Dict[str, Any]) -> None:
        """
        Set extraction info from dictionary.

        Args:
            info: Dictionary with extraction info
        """
        self.extraction_info = json.dumps(info) if info else None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Transcription":
        """
        Create Transcription instance from dictionary.

        Args:
            data: Dictionary with transcription data

        Returns:
            Transcription instance
        """
        return cls(
            id=data.get("id"),
            user_id=data.get("user_id", 0),
            title=data.get("title"),
            filename=data.get("filename", ""),
            s3_key=data.get("s3_key", ""),
            file_size=data.get("file_size", 0),
            duration=data.get("duration"),
            raw_transcription=data.get("raw_transcription"),
            processed_transcription=data.get("processed_transcription"),
            extraction_info=data.get("extraction_info"),
            status=data.get("status", "pending"),
            error_message=data.get("error_message"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert Transcription to dictionary.

        Returns:
            Dictionary representation of Transcription
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "title": self.title,
            "filename": self.filename,
            "s3_key": self.s3_key,
            "file_size": self.file_size,
            "duration": self.duration,
            "raw_transcription": self.raw_transcription,
            "processed_transcription": self.processed_transcription,
            "extraction_info": self.extraction_info,
            "status": self.status,
            "error_message": self.error_message,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class TranscriptionRepository:
    """Repository for Transcription database operations."""

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize repository.

        Args:
            db_manager: DatabaseManager instance
        """
        self._db = db_manager

    def create(self, transcription: Transcription) -> Transcription:
        """
        Create new transcription record in database.

        Args:
            transcription: Transcription instance to create

        Returns:
            Created Transcription with ID and timestamps
        """
        query = """
            INSERT INTO transcriptions (
                user_id, title, filename, s3_key, file_size, 
                duration, raw_transcription, processed_transcription,
                extraction_info, status, error_message
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id, user_id, title, filename, s3_key, file_size, duration,
                      raw_transcription, processed_transcription, extraction_info,
                      status, error_message, created_at, updated_at;
        """
        result = self._db.execute_query(
            query,
            (
                transcription.user_id, transcription.title, transcription.filename,
                transcription.s3_key, transcription.file_size, transcription.duration,
                transcription.raw_transcription, transcription.processed_transcription,
                transcription.extraction_info, transcription.status, transcription.error_message
            ),
            fetch_one=True
        )
        return Transcription.from_dict(dict(result))

    def get_by_id(self, transcription_id: int) -> Optional[Transcription]:
        """
        Get transcription by ID.

        Args:
            transcription_id: Transcription ID

        Returns:
            Transcription instance or None if not found
        """
        query = """
            SELECT id, user_id, title, filename, s3_key, file_size, duration,
                   raw_transcription, processed_transcription, extraction_info,
                   status, error_message, created_at, updated_at
            FROM transcriptions
            WHERE id = %s;
        """
        result = self._db.execute_query(query, (transcription_id,), fetch_one=True)
        return Transcription.from_dict(dict(result)) if result else None

    def get_by_user(
        self, 
        user_id: int, 
        limit: int = 100, 
        offset: int = 0
    ) -> List[Transcription]:
        """
        Get transcriptions by user ID with pagination.

        Args:
            user_id: User ID
            limit: Maximum number of transcriptions to return
            offset: Number of transcriptions to skip

        Returns:
            List of Transcription instances
        """
        query = """
            SELECT id, user_id, title, filename, s3_key, file_size, duration,
                   raw_transcription, processed_transcription, extraction_info,
                   status, error_message, created_at, updated_at
            FROM transcriptions
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s;
        """
        results = self._db.execute_query(
            query, 
            (user_id, limit, offset), 
            fetch_all=True
        )
        return [Transcription.from_dict(dict(row)) for row in results]

    def update(self, transcription: Transcription) -> Optional[Transcription]:
        """
        Update existing transcription.

        Args:
            transcription: Transcription instance with updated data

        Returns:
            Updated Transcription or None if not found
        """
        query = """
            UPDATE transcriptions
            SET title = %s,
                status = %s,
                raw_transcription = %s,
                processed_transcription = %s,
                extraction_info = %s,
                error_message = %s,
                duration = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING id, user_id, title, filename, s3_key, file_size, duration,
                      raw_transcription, processed_transcription, extraction_info,
                      status, error_message, created_at, updated_at;
        """
        result = self._db.execute_query(
            query,
            (
                transcription.title, transcription.status,
                transcription.raw_transcription, transcription.processed_transcription,
                transcription.extraction_info, transcription.error_message,
                transcription.duration, transcription.id
            ),
            fetch_one=True
        )
        return Transcription.from_dict(dict(result)) if result else None

    def delete(self, transcription_id: int) -> bool:
        """
        Delete transcription by ID.

        Args:
            transcription_id: Transcription ID

        Returns:
            True if deleted
        """
        query = "DELETE FROM transcriptions WHERE id = %s;"
        self._db.execute_query(query, (transcription_id,), fetch_all=False)
        return True

