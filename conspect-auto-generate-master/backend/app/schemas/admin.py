"""Admin API schemas."""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field


class UserResponse(BaseModel):
    """Response schema for user data."""

    id: int = Field(..., description="User ID")
    email: str = Field(..., description="Email address")
    username: str = Field(..., description="Username")
    is_active: bool = Field(..., description="Whether user is active")
    is_admin: bool = Field(..., description="Whether user is admin")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")


class UserListResponse(BaseModel):
    """Response schema for user list."""

    users: List[UserResponse] = Field(..., description="List of users")


class UserUpdateRequest(BaseModel):
    """Request schema for updating user."""

    is_active: Optional[bool] = Field(None, description="Whether user should be active")

