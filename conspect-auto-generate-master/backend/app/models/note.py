"""Note model and database operations."""

from typing import Optional, List, Dict, Any
from datetime import datetime

from app.database import DatabaseManager


class Note:
    """Note entity representing a lecture note."""

    def __init__(
        self,
        id: Optional[int] = None,
        title: Optional[str] = None,
        transcription: str = "",
        code: str = "",
        generated_note: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        """
        Initialize Note instance.

        Args:
            id: Note ID
            title: Note title
            transcription: Lecture transcription
            code: Lecture code
            generated_note: Generated markdown note
            created_at: Creation timestamp
            updated_at: Last update timestamp
        """
        self.id = id
        self.title = title
        self.transcription = transcription
        self.code = code
        self.generated_note = generated_note
        self.created_at = created_at
        self.updated_at = updated_at

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Note":
        """
        Create Note instance from dictionary.

        Args:
            data: Dictionary with note data

        Returns:
            Note instance
        """
        return cls(
            id=data.get("id"),
            title=data.get("title"),
            transcription=data.get("transcription", ""),
            code=data.get("code", ""),
            generated_note=data.get("generated_note"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert Note to dictionary.

        Returns:
            Dictionary representation of Note
        """
        return {
            "id": self.id,
            "title": self.title,
            "transcription": self.transcription,
            "code": self.code,
            "generated_note": self.generated_note,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class NoteRepository:
    """Repository for Note database operations."""

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize repository.

        Args:
            db_manager: DatabaseManager instance
        """
        self._db = db_manager

    def create(self, note: Note) -> Note:
        """
        Create new note in database.

        Args:
            note: Note instance to create

        Returns:
            Created Note with ID and timestamps
        """
        query = """
            INSERT INTO notes (title, transcription, code, generated_note)
            VALUES (%s, %s, %s, %s)
            RETURNING id, title, transcription, code, generated_note, created_at, updated_at;
        """
        result = self._db.execute_query(
            query,
            (note.title, note.transcription, note.code, note.generated_note),
            fetch_one=True
        )
        return Note.from_dict(dict(result))

    def get_by_id(self, note_id: int) -> Optional[Note]:
        """
        Get note by ID.

        Args:
            note_id: Note ID

        Returns:
            Note instance or None if not found
        """
        query = """
            SELECT id, title, transcription, code, generated_note, created_at, updated_at
            FROM notes
            WHERE id = %s;
        """
        result = self._db.execute_query(query, (note_id,), fetch_one=True)
        return Note.from_dict(dict(result)) if result else None

    def get_all(self, limit: int = 100, offset: int = 0) -> List[Note]:
        """
        Get all notes with pagination.

        Args:
            limit: Maximum number of notes to return
            offset: Number of notes to skip

        Returns:
            List of Note instances
        """
        query = """
            SELECT id, title, transcription, code, generated_note, created_at, updated_at
            FROM notes
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s;
        """
        results = self._db.execute_query(query, (limit, offset), fetch_all=True)
        return [Note.from_dict(dict(row)) for row in results]

    def update(self, note: Note) -> Optional[Note]:
        """
        Update existing note.

        Args:
            note: Note instance with updated data

        Returns:
            Updated Note or None if not found
        """
        query = """
            UPDATE notes
            SET title = %s,
                transcription = %s,
                code = %s,
                generated_note = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING id, title, transcription, code, generated_note, created_at, updated_at;
        """
        result = self._db.execute_query(
            query,
            (note.title, note.transcription, note.code, note.generated_note, note.id),
            fetch_one=True
        )
        return Note.from_dict(dict(result)) if result else None

    def delete(self, note_id: int) -> bool:
        """
        Delete note by ID.

        Args:
            note_id: Note ID

        Returns:
            True if deleted, False if not found
        """
        query = "DELETE FROM notes WHERE id = %s;"
        self._db.execute_query(query, (note_id,), fetch_all=False)
        return True

