from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


PolicyType = Literal["platform", "tenant"]


class PolicyCreateRequest(BaseModel):
    policy_id: str = Field(..., min_length=3, max_length=160)
    display_name: str = Field(..., min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    version: str = Field(default="1.0", min_length=1, max_length=40)
    active: bool = True
    policy_type: PolicyType = "tenant"
    rules: dict[str, Any] = Field(default_factory=dict)

    @field_validator("policy_id")
    @classmethod
    def normalize_policy_id(cls, value: str) -> str:
        normalized = value.strip().lower().replace("_", "-")
        allowed = set("abcdefghijklmnopqrstuvwxyz0123456789-.")
        if any(char not in allowed for char in normalized):
            raise ValueError("policy_id may contain only letters, numbers, dots, and hyphens")
        return normalized


class PolicyUpdateRequest(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    version: str | None = Field(default=None, min_length=1, max_length=40)
    active: bool | None = None
    rules: dict[str, Any] | None = None


class PolicyResponse(BaseModel):
    policy_id: str
    org_id: str
    display_name: str | None = None
    description: str | None = None
    version: str | None = None
    active: bool
    policy_type: str
    editable: bool
    rules: dict[str, Any]
    created_at: datetime
    updated_at: datetime | None = None
