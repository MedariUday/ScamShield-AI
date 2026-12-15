"""Pydantic schemas for Scam Reporting and Admin management."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from app.models.constants import SCAM_CATEGORIES, VALID_REPORT_STATUSES, VALID_ROLES


class CreateScamReportRequest(BaseModel):
    scam_type: str = Field(..., min_length=2, max_length=100)
    message: str = Field(..., min_length=5, max_length=10000)
    suspicious_url: Optional[str] = Field(None, max_length=2048)
    description: str = Field(..., min_length=5, max_length=5000)
    additional_details: Optional[str] = Field(None, max_length=2000)

    @field_validator("scam_type")
    @classmethod
    def validate_scam_type(cls, v: str) -> str:
        cleaned = v.strip()
        if cleaned not in SCAM_CATEGORIES and cleaned != "Other":
            raise ValueError(f"Unsupported scam type. Allowed: {', '.join(SCAM_CATEGORIES + ['Other'])}")
        return cleaned


class UpdateReportStatusRequest(BaseModel):
    status: str
    admin_notes: Optional[str] = Field(None, max_length=1000)

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in VALID_REPORT_STATUSES:
            raise ValueError(f"Invalid status. Allowed: {', '.join(sorted(VALID_REPORT_STATUSES))}")
        return v


class UpdateUserRoleRequest(BaseModel):
    role: str

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        if v not in VALID_ROLES:
            raise ValueError("Role must be 'user' or 'admin'.")
        return v


class ScamReportResponse(BaseModel):
    id: str
    user_id: str
    reporter_name: Optional[str] = None
    reporter_email: Optional[str] = None
    scam_type: str
    message: str
    suspicious_url: Optional[str] = None
    description: str
    additional_details: Optional[str] = None
    status: str
    admin_notes: Optional[str] = None
    created_at: datetime
