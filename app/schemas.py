"""Pydantic schemas for validation."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, field_validator

from app.utils.constants import DEFAULT_STATUS, STATUS_KEYS
from app.utils.helpers import is_valid_email


class ClientCreate(BaseModel):
    full_name: str
    email: str = ""
    phone: str = ""
    address: str = ""
    company: str = ""
    description: str = ""
    photo_path: str = ""
    telegram: str = ""
    discord: str = ""
    website: str = ""
    other_contact: str = ""
    status: str = DEFAULT_STATUS

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Full name is required.")
        return v

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip()
        if v and not is_valid_email(v):
            raise ValueError("Invalid email address.")
        return v

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in STATUS_KEYS:
            raise ValueError(f"Invalid status: {v}")
        return v


class ClientUpdate(ClientCreate):
    full_name: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("Full name is required.")
        return v


class NoteCreate(BaseModel):
    content: str

    @field_validator("content")
    @classmethod
    def validate_content(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Note content cannot be empty.")
        return v
