"""Scan History and User Feedback routes backed by MongoDB ScanHistory & Feedback."""

from datetime import datetime, timezone
from typing import Any, Dict, Optional

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo import ASCENDING, DESCENDING

from app.database.mongodb import (
    get_feedback_collection,
    get_scan_history_collection,
)
from app.middleware.auth import get_current_user
from app.models.constants import VALID_RISK_LEVELS, VALID_SCAN_TYPES
from app.schemas.scan import FeedbackRequest
from app.utils.security import mask_sensitive_preview

router = APIRouter(prefix="/api/history", tags=["Scan History"])


def _serialize_history_item(doc: Dict[str, Any], include_full: bool = False) -> Dict[str, Any]:
    item = {
        "id": str(doc["_id"]),
        "scan_type": doc["scan_type"],
        "scanned_content_preview": doc.get("content_preview")
        or mask_sensitive_preview(doc.get("scanned_content", "")),
        "prediction": doc["prediction"],
        "risk_score": doc["risk_score"],
        "risk_level": doc["risk_level"],
        "ml_probability": doc.get("ml_probability"),
        "confidence_score": doc.get("confidence_score"),
        "category": doc.get("category", "Legitimate"),
        "created_at": doc["created_at"],
    }
    if include_full:
        item.update(
            {
                "scanned_content": doc.get("scanned_content", ""),
                "confidence_note": doc.get("confidence_note", ""),
                "suspicious_keywords": doc.get("suspicious_keywords", []),
                "rule_indicators": doc.get("rule_indicators", []),
                "explanation": doc.get("explanation", ""),
                "recommendations": doc.get("recommendations", []),
                "details": doc.get("details", {}),
            }
        )
    return item


@router.get("")
def list_scan_history(
    search: Optional[str] = Query(None, max_length=200),
    scan_type: Optional[str] = Query(None),
    risk_level: Optional[str] = Query(None),
    sort: str = Query("desc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """List paginated scan history for the current user with search, filters, and date sorting."""
    collection = get_scan_history_collection()
    query: Dict[str, Any] = {"user_id": current_user["id"]}

    if scan_type and scan_type.lower() in VALID_SCAN_TYPES:
        query["scan_type"] = scan_type.lower()

    if risk_level and risk_level in VALID_RISK_LEVELS:
        query["risk_level"] = risk_level

    if search and search.strip():
        pattern = {"$regex": search.strip(), "$options": "i"}
        query["$or"] = [
            {"scanned_content": pattern},
            {"category": pattern},
            {"prediction": pattern},
            {"explanation": pattern},
        ]

    total = collection.count_documents(query)
    sort_dir = DESCENDING if sort == "desc" else ASCENDING
    skip = (page - 1) * limit

    cursor = (
        collection.find(query)
        .sort("created_at", sort_dir)
        .skip(skip)
        .limit(limit)
    )
    items = [_serialize_history_item(doc, include_full=False) for doc in cursor]
    total_pages = max(1, (total + limit - 1) // limit)

    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
    }


@router.get("/{scan_id}")
def get_scan_detail(
    scan_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Retrieve full analysis details for a specific scan owned by the user (or any scan for admin)."""
    if not ObjectId.is_valid(scan_id):
        raise HTTPException(status_code=400, detail="Invalid scan ID format.")

    collection = get_scan_history_collection()
    doc = collection.find_one({"_id": ObjectId(scan_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Scan record not found.")

    if doc["user_id"] != current_user["id"] and current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to view this scan.")

    return _serialize_history_item(doc, include_full=True)


@router.delete("/{scan_id}", status_code=status.HTTP_200_OK)
def delete_scan(
    scan_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Delete a scan history entry belonging to the authenticated user."""
    if not ObjectId.is_valid(scan_id):
        raise HTTPException(status_code=400, detail="Invalid scan ID format.")

    collection = get_scan_history_collection()
    doc = collection.find_one({"_id": ObjectId(scan_id)})
    if not doc:
        raise HTTPException(status_code=404, detail="Scan record not found.")

    if doc["user_id"] != current_user["id"] and current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this scan.")

    collection.delete_one({"_id": ObjectId(scan_id)})
    return {"message": "Scan history entry deleted successfully.", "deleted_id": scan_id}


@router.post("/{scan_id}/feedback", status_code=status.HTTP_201_CREATED)
def submit_scan_feedback(
    scan_id: str,
    payload: FeedbackRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Submit user feedback on a scan result, persisted in MongoDB Feedback collection."""
    if not ObjectId.is_valid(scan_id):
        raise HTTPException(status_code=400, detail="Invalid scan ID format.")

    scan = get_scan_history_collection().find_one({"_id": ObjectId(scan_id)})
    if not scan:
        raise HTTPException(status_code=404, detail="Scan record not found.")

    now = datetime.now(timezone.utc)
    fb_doc = {
        "user_id": current_user["id"],
        "scan_id": scan_id,
        "feedback": payload.feedback.strip(),
        "is_accurate": payload.is_accurate,
        "created_at": now,
    }
    res = get_feedback_collection().insert_one(fb_doc)
    return {
        "id": str(res.inserted_id),
        "message": "Thank you! Your feedback has been recorded.",
        "created_at": now,
    }
