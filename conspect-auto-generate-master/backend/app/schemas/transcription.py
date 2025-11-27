"""Transcription schemas for API."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class TranscriptionUploadRequest(BaseModel):
    """Request for transcription upload with extraction info."""

    title: Optional[str] = Field(None, description="Transcription title")
    extraction_info: Optional[str] = Field(
        None,
        description="Information about what to extract from transcription"
    )


class TranscriptionUploadFromURLRequest(BaseModel):
    """Request for transcription upload from URL."""

    url: str = Field(..., description="Video URL (YouTube, Google Drive, or direct link)")
    title: Optional[str] = Field(None, description="Transcription title")
    extraction_info: Optional[str] = Field(
        None,
        description="Information about what to extract from transcription"
    )


class TranscriptionUploadResponse(BaseModel):
    """Response after transcription upload."""

    id: int = Field(..., description="Transcription ID")
    filename: str = Field(..., description="Original filename")
    status: str = Field(..., description="Processing status")
    created_at: datetime = Field(..., description="Upload timestamp")


class TranscriptionResponse(BaseModel):
    """Complete transcription response."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Transcription ID")
    title: Optional[str] = Field(None, description="Transcription title")
    filename: str = Field(..., description="Original filename")
    file_size: int = Field(..., description="File size in bytes")
    duration: Optional[int] = Field(None, description="Duration in seconds")
    raw_transcription: Optional[str] = Field(None, description="Raw transcription from Vosk")
    processed_transcription: Optional[str] = Field(None, description="Processed transcription from LLM")
    extraction_info: Optional[str] = Field(None, description="Extraction information")
    status: str = Field(..., description="Processing status")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    created_at: datetime = Field(..., description="Upload timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class TranscriptionStatusResponse(BaseModel):
    """Transcription processing status response."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Transcription ID")
    title: Optional[str] = Field(None, description="Transcription title")
    filename: str = Field(..., description="Original filename")
    status: str = Field(..., description="Processing status")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    created_at: datetime = Field(..., description="Upload timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class TranscriptionListResponse(BaseModel):
    """Transcription list item response."""

    id: int = Field(..., description="Transcription ID")
    title: Optional[str] = Field(None, description="Transcription title")
    filename: str = Field(..., description="Original filename")
    status: str = Field(..., description="Processing status")
    duration: Optional[int] = Field(None, description="Duration in seconds")
    processed_transcription: Optional[str] = Field(None, description="Processed transcription (truncated)")
    created_at: datetime = Field(..., description="Upload timestamp")


class QuestionRequest(BaseModel):
    """Request for asking a question about transcription."""

    question: str = Field(..., description="Question about the transcription", min_length=1)


class QuestionResponse(BaseModel):
    """Response with answer to question."""

    answer: str = Field(..., description="Answer to the question")
    transcription_id: int = Field(..., description="Transcription ID")

