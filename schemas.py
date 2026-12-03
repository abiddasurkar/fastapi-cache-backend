from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StrictBaseModel(BaseModel):
    """Base model enforcing strict types and forbidding extra attributes."""
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        from_attributes=True,
    )


class UserProfile(StrictBaseModel):
    bio: str | None = Field(default=None, max_length=500)
    avatar_url: str | None = Field(default=None)


class UserResponse(StrictBaseModel):
    id: int = Field(..., ge=1, description="Unique user identifier")
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr = Field(..., description="User's email address")
    is_active: bool = Field(default=True)
    profile: UserProfile = Field(default_factory=UserProfile)
    created_at: datetime = Field(..., description="Timestamp of user registration")
