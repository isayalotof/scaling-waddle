"""Service for note management operations."""

from typing import Optional, List

from app.models.note import Note, NoteRepository
from app.services.llm_service import NoteGenerationService


class NoteService:
    """Service for managing lecture notes."""

    def __init__(
        self,
        note_repository: NoteRepository,
        generation_service: NoteGenerationService
    ):
        """
        Initialize note service.

        Args:
            note_repository: NoteRepository instance
            generation_service: NoteGenerationService instance
        """
        self._repository = note_repository
        self._generation_service = generation_service

    def create_and_generate_note(
        self,
        transcription: str,
        code: str,
        title: Optional[str] = None
    ) -> Note:
        """
        Create note and generate markdown content.

        Args:
            transcription: Lecture transcription
            code: Code from lecture
            title: Optional note title

        Returns:
            Created Note with generated content

        Raises:
            ValueError: If inputs are invalid
            RuntimeError: If generation fails
        """
        # Validate inputs
        self._generation_service.validate_inputs(transcription, code)

        # Generate note content
        generated_content = self._generation_service.generate_professional_note(
            transcription=transcription,
            code=code,
            title=title
        )

        # Create note in database
        note = Note(
            title=title,
            transcription=transcription,
            code=code,
            generated_note=generated_content
        )

        return self._repository.create(note)

    def get_note(self, note_id: int) -> Optional[Note]:
        """
        Get note by ID.

        Args:
            note_id: Note ID

        Returns:
            Note instance or None if not found
        """
        return self._repository.get_by_id(note_id)

    def list_notes(self, limit: int = 100, offset: int = 0) -> List[Note]:
        """
        List all notes with pagination.

        Args:
            limit: Maximum number of notes
            offset: Number of notes to skip

        Returns:
            List of Note instances
        """
        return self._repository.get_all(limit=limit, offset=offset)

    def delete_note(self, note_id: int) -> bool:
        """
        Delete note by ID.

        Args:
            note_id: Note ID

        Returns:
            True if deleted successfully
        """
        return self._repository.delete(note_id)

    def regenerate_note(self, note_id: int) -> Optional[Note]:
        """
        Regenerate markdown content for existing note.

        Args:
            note_id: Note ID

        Returns:
            Updated Note or None if not found
        """
        note = self._repository.get_by_id(note_id)
        if not note:
            return None

        # Generate new content
        generated_content = self._generation_service.generate_professional_note(
            transcription=note.transcription,
            code=note.code,
            title=note.title
        )

        # Update note
        note.generated_note = generated_content
        return self._repository.update(note)

