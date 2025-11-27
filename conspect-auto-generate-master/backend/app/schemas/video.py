"""Video upload and processing schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class VideoUploadResponse(BaseModel):
    """Response after video upload."""

    id: int = Field(..., description="Video ID")
    filename: str = Field(..., description="Original filename")
    status: str = Field(..., description="Processing status")
    created_at: datetime = Field(..., description="Upload timestamp")


class VideoStatusResponse(BaseModel):
    """Video processing status response."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Video ID")
    title: Optional[str] = Field(None, description="Video title")
    filename: str = Field(..., description="Original filename")
    file_size: int = Field(..., description="File size in bytes")
    duration: Optional[float] = Field(None, description="Duration in seconds")
    status: str = Field(..., description="Processing status")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    created_at: datetime = Field(..., description="Upload timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class VideoResultResponse(BaseModel):
    """Complete video processing result."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Video ID")
    title: Optional[str] = Field(None, description="Video title")
    filename: str = Field(..., description="Original filename")
    duration: Optional[float] = Field(None, description="Duration in seconds")
    status: str = Field(..., description="Processing status")
    transcription: Optional[str] = Field(None, description="Generated transcription")
    code: Optional[str] = Field(None, description="Extracted code")
    generated_note: Optional[str] = Field(None, description="Generated markdown note")
    created_at: datetime = Field(..., description="Upload timestamp")


class VideoListResponse(BaseModel):
    """Video list item response."""

    id: int = Field(..., description="Video ID")
    title: Optional[str] = Field(None, description="Video title")
    filename: str = Field(..., description="Original filename")
    status: str = Field(..., description="Processing status")
    duration: Optional[float] = Field(None, description="Duration in seconds")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    generated_note: Optional[str] = Field(None, description="Generated markdown note")
    created_at: datetime = Field(..., description="Upload timestamp")

