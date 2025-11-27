"""Video model and database operations."""

from typing import Optional, List, Dict, Any
from datetime import datetime

from app.database import DatabaseManager


class Video:
    """Video entity representing an uploaded video file."""

    def __init__(
        self,
        id: Optional[int] = None,
        user_id: int = 0,
        title: Optional[str] = None,
        filename: str = "",
        s3_key: str = "",
        file_size: int = 0,
        duration: Optional[float] = None,
        status: str = "pending",  # pending, processing, completed, failed
        transcription: Optional[str] = None,
        code: Optional[str] = None,
        generated_note: Optional[str] = None,
        error_message: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        """
        Initialize Video instance.

        Args:
            id: Video ID
            user_id: Owner user ID
            title: Video title
            filename: Original filename
            s3_key: S3 storage key
            file_size: File size in bytes
            duration: Video duration in seconds
            status: Processing status
            transcription: Generated transcription
            code: Extracted code
            generated_note: Generated markdown note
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
        self.status = status
        self.transcription = transcription
        self.code = code
        self.generated_note = generated_note
        self.error_message = error_message
        self.created_at = created_at
        self.updated_at = updated_at

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Video":
        """
        Create Video instance from dictionary.

        Args:
            data: Dictionary with video data

        Returns:
            Video instance
        """
        return cls(
            id=data.get("id"),
            user_id=data.get("user_id", 0),
            title=data.get("title"),
            filename=data.get("filename", ""),
            s3_key=data.get("s3_key", ""),
            file_size=data.get("file_size", 0),
            duration=data.get("duration"),
            status=data.get("status", "pending"),
            transcription=data.get("transcription"),
            code=data.get("code"),
            generated_note=data.get("generated_note"),
            error_message=data.get("error_message"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert Video to dictionary.

        Returns:
            Dictionary representation of Video
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "title": self.title,
            "filename": self.filename,
            "s3_key": self.s3_key,
            "file_size": self.file_size,
            "duration": self.duration,
            "status": self.status,
            "transcription": self.transcription,
            "code": self.code,
            "generated_note": self.generated_note,
            "error_message": self.error_message,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class VideoRepository:
    """Repository for Video database operations."""

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize repository.

        Args:
            db_manager: DatabaseManager instance
        """
        self._db = db_manager

    def create(self, video: Video) -> Video:
        """
        Create new video record in database.

        Args:
            video: Video instance to create

        Returns:
            Created Video with ID and timestamps
        """
        query = """
            INSERT INTO videos (
                user_id, title, filename, s3_key, file_size, 
                duration, status, error_message
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id, user_id, title, filename, s3_key, file_size, duration,
                      status, transcription, code, generated_note, error_message,
                      created_at, updated_at;
        """
        result = self._db.execute_query(
            query,
            (
                video.user_id, video.title, video.filename, video.s3_key,
                video.file_size, video.duration, video.status, video.error_message
            ),
            fetch_one=True
        )
        return Video.from_dict(dict(result))

    def get_by_id(self, video_id: int) -> Optional[Video]:
        """
        Get video by ID.

        Args:
            video_id: Video ID

        Returns:
            Video instance or None if not found
        """
        query = """
            SELECT id, user_id, title, filename, s3_key, file_size, duration,
                   status, transcription, code, generated_note, error_message,
                   created_at, updated_at
            FROM videos
            WHERE id = %s;
        """
        result = self._db.execute_query(query, (video_id,), fetch_one=True)
        return Video.from_dict(dict(result)) if result else None

    def get_by_user(
        self, 
        user_id: int, 
        limit: int = 100, 
        offset: int = 0
    ) -> List[Video]:
        """
        Get videos by user ID with pagination.

        Args:
            user_id: User ID
            limit: Maximum number of videos to return
            offset: Number of videos to skip

        Returns:
            List of Video instances
        """
        query = """
            SELECT id, user_id, title, filename, s3_key, file_size, duration,
                   status, transcription, code, generated_note, error_message,
                   created_at, updated_at
            FROM videos
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s;
        """
        results = self._db.execute_query(
            query, 
            (user_id, limit, offset), 
            fetch_all=True
        )
        return [Video.from_dict(dict(row)) for row in results]

    def update(self, video: Video) -> Optional[Video]:
        """
        Update existing video.

        Args:
            video: Video instance with updated data

        Returns:
            Updated Video or None if not found
        """
        query = """
            UPDATE videos
            SET title = %s,
                status = %s,
                transcription = %s,
                code = %s,
                generated_note = %s,
                error_message = %s,
                duration = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING id, user_id, title, filename, s3_key, file_size, duration,
                      status, transcription, code, generated_note, error_message,
                      created_at, updated_at;
        """
        result = self._db.execute_query(
            query,
            (
                video.title, video.status, video.transcription, video.code,
                video.generated_note, video.error_message, video.duration,
                video.id
            ),
            fetch_one=True
        )
        return Video.from_dict(dict(result)) if result else None

    def delete(self, video_id: int) -> bool:
        """
        Delete video by ID.

        Args:
            video_id: Video ID

        Returns:
            True if deleted
        """
        query = "DELETE FROM videos WHERE id = %s;"
        self._db.execute_query(query, (video_id,), fetch_all=False)
        return True

