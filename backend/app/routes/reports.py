"""Community Scam Reporting routes backed by MongoDB ScamReports collection."""

from datetime import datetime, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, status
from pymongo import DESCENDING

from app.database.mongodb import get_scam_reports_collection
from app.middleware.auth import get_current_user
from app.schemas.report import CreateScamReportRequest, ScamReportResponse

router = APIRouter(prefix="/api/reports", tags=["Scam Reports"])


def _serialize_report(doc: Dict[str, Any]) -> ScamReportResponse:
    return ScamReportResponse(
        id=str(doc["_id"]),
        user_id=doc["user_id"],
        reporter_name=doc.get("reporter_name"),
        reporter_email=doc.get("reporter_email"),
        scam_type=doc["scam_type"],
        message=doc["message"],
        suspicious_url=doc.get("suspicious_url"),
        description=doc["description"],
        additional_details=doc.get("additional_details"),
        status=doc.get("status", "Pending"),
        admin_notes=doc.get("admin_notes"),
        created_at=doc["created_at"],
    )


@router.post("", response_model=ScamReportResponse, status_code=status.HTTP_201_CREATED)
def submit_scam_report(
    payload: CreateScamReportRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Submit a new suspicious scam message or URL report for admin review."""
    now = datetime.now(timezone.utc)
    doc = {
        "user_id": current_user["id"],
        "reporter_name": current_user["full_name"],
        "reporter_email": current_user["email"],
        "scam_type": payload.scam_type,
        "message": payload.message.strip(),
        "suspicious_url": payload.suspicious_url.strip() if payload.suspicious_url else None,
        "description": payload.description.strip(),
        "additional_details": payload.additional_details.strip()
        if payload.additional_details
        else None,
        "status": "Pending",
        "admin_notes": None,
        "created_at": now,
    }
    res = get_scam_reports_collection().insert_one(doc)
    doc["_id"] = res.inserted_id
    return _serialize_report(doc)


@router.get("", response_model=List[ScamReportResponse])
def list_my_reports(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Return all scam reports submitted by the currently authenticated user."""
    cursor = (
        get_scam_reports_collection()
        .find({"user_id": current_user["id"]})
        .sort("created_at", DESCENDING)
        .limit(100)
    )
    return [_serialize_report(doc) for doc in cursor]
