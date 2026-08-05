"""Authentication schemas."""
from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    """OAuth2 access token."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class LoginRequest(BaseModel):
    """Login payload."""

    username: str = Field(..., min_length=1, max_length=64)
    password: str = Field(..., min_length=6, max_length=128)


class RegisterRequest(BaseModel):
    """Registration payload."""

    email: EmailStr
    username: str = Field(..., min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_\-]+$")
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=128)


class PasswordChange(BaseModel):
    """Change password payload."""

    old_password: str
    new_password: str = Field(..., min_length=8, max_length=128)


__all__ = ["Token", "LoginRequest", "RegisterRequest", "PasswordChange"]
