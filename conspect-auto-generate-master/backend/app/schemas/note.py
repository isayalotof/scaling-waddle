"""Schemas for lecture note operations."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class NoteCreateRequest(BaseModel):
    """Request schema for creating a new note."""

    transcription: str = Field(
        ...,
        min_length=1,
        description="Transcription of the lecture"
    )
    code: str = Field(
        ...,
        min_length=1,
        description="Code written during the lecture"
    )
    title: Optional[str] = Field(
        None,
        max_length=255,
        description="Optional title for the note"
    )


class NoteResponse(BaseModel):
    """Response schema for note data."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Note ID")
    title: Optional[str] = Field(None, description="Note title")
    transcription: str = Field(..., description="Lecture transcription")
    code: str = Field(..., description="Lecture code")
    generated_note: Optional[str] = Field(None, description="Generated markdown note")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class NoteGenerateResponse(BaseModel):
    """Response schema for note generation."""

    id: int = Field(..., description="Note ID")
    generated_note: str = Field(..., description="Generated markdown note")
    created_at: datetime = Field(..., description="Creation timestamp")


class ErrorResponse(BaseModel):
    """Error response schema."""

    detail: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code")

