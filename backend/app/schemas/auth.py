from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=6, max_length=128)
    preferred_language: Literal["bn", "ctg", "en"] = "bn"
    district: str = Field(default="", max_length=80)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class ProfileSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    preferred_language: str
    district: str
    emergency_contact_masked: str
    data_consent: bool
    updated_at: datetime | None = None


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    preferred_language: Literal["bn", "ctg", "en"] | None = None
    district: str | None = Field(default=None, max_length=80)
    emergency_contact: str | None = Field(default=None, max_length=40)
    data_consent: bool | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    created_at: datetime
    profile: ProfileSchema | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
