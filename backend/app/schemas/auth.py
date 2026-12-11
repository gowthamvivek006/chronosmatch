"""Authentication schemas for user registration and login."""
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    """Schema for user credentials on login."""
    email: str = Field(..., description="User email address")
    password: str = Field(..., min_length=4, description="User password")


class RegisterRequest(BaseModel):
    """Schema for creating a new user account."""
    email: str = Field(..., description="Unique email address")
    password: str = Field(..., min_length=8, description="At least 8 characters with uppercase, lowercase, number and special character")
    full_name: Optional[str] = Field(default="", description="Optional display name")
    account_id: Optional[str] = Field(default=None, description="Optional custom trader account id")
    otp: str = Field(..., min_length=6, max_length=6, description="Six-digit email verification code")


class AuthResponse(BaseModel):
    """Authentication response payload containing session information."""
    access_token: str
    token_type: str = "bearer"
    email: str
    account_id: str
    full_name: str
    message: str = "Authenticated successfully"

    model_config = ConfigDict(from_attributes=True)


class UserProfileResponse(BaseModel):
    """Public user profile response."""
    email: str
    account_id: str
    full_name: str

    model_config = ConfigDict(from_attributes=True)
