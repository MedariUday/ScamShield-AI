"""Pydantic schemas for Message, Email, and URL scanning endpoints."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class MessageScanRequest(BaseModel):
    message: str = Field(..., min_length=3, max_length=10000)

    @field_validator("message")
    @classmethod
    def strip_message(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 3:
            raise ValueError("Please enter a valid message (at least 3 characters).")
        return cleaned


class EmailScanRequest(BaseModel):
    sender_email: str = Field(..., min_length=3, max_length=320)
    subject: str = Field(..., min_length=1, max_length=500)
    body: str = Field(..., min_length=5, max_length=20000)

    @field_validator("sender_email")
    @classmethod
    def validate_sender(cls, v: str) -> str:
        cleaned = v.strip()
        if "@" not in cleaned or "." not in cleaned.split("@")[-1]:
            raise ValueError("Please enter a valid sender email address.")
        return cleaned


class UrlScanRequest(BaseModel):
    url: str = Field(..., min_length=4, max_length=2048)

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        cleaned = v.strip()
        if " " in cleaned or "." not in cleaned:
            raise ValueError("Please enter a valid URL (e.g., https://example.com).")
        if cleaned.lower().startswith(("javascript:", "data:", "file:")):
            raise ValueError("Unsupported URL scheme.")
        return cleaned


class ScanAnalysisResponse(BaseModel):
    scan_id: str
    scan_type: str
    prediction: str  # Safe / Suspicious / Scam (or Phishing for URL)
    risk_score: int  # 0 - 100
    risk_level: str  # Low / Medium / High
    ml_probability: float  # Raw model class probability (0.0 - 1.0)
    confidence_score: float  # Model boundary certainty percentage (0.0 - 100.0)
    confidence_note: str
    category: str
    suspicious_keywords: List[str] = Field(default_factory=list)
    rule_indicators: List[str] = Field(default_factory=list)
    explanation: str
    recommendations: List[str] = Field(default_factory=list)
    details: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime


class FeedbackRequest(BaseModel):
    feedback: str = Field(..., min_length=2, max_length=500)
    is_accurate: Optional[bool] = None
