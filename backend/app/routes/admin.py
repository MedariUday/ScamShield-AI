"""Admin Dashboard & Management routes protected strictly by Admin RBAC."""

from typing import Any, Dict, Optional

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo import DESCENDING

from app.database.mongodb import (
    get_feedback_collection,
    get_scam_reports_collection,
    get_scan_history_collection,
    get_users_collection,
)
from app.middleware.auth import require_admin
from app.schemas.report import UpdateReportStatusRequest, UpdateUserRoleRequest
from app.utils.security import mask_sensitive_preview

router = APIRouter(prefix="/api/admin", tags=["Admin Management"])


@router.get("/overview")
def get_admin_overview(admin_user: Dict[str, Any] = Depends(require_admin)):
    """Aggregate platform-wide metrics, category analytics, and recent user activities."""
    users_col = get_users_collection()
    scans_col = get_scan_history_collection()
    reports_col = get_scam_reports_collection()
    feedback_col = get_feedback_collection()

    total_users = users_col.count_documents({})
    total_scans = scans_col.count_documents({})
    total_scams_detected = scans_col.count_documents(
        {"prediction": {"$in": ["Scam", "Phishing"]}}
    )
    total_reported_scams = reports_col.count_documents({})
    pending_reports = reports_col.count_documents({"status": "Pending"})
    total_feedback = feedback_col.count_documents({})

    # Category analytics across all platform scans
    cat_agg = list(
        scans_col.aggregate(
            [
                {"$match": {"category": {"$ne": "Legitimate"}}},
                {"$group": {"_id": "$category", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}},
            ]
        )
    )
    category_analytics = [{"category": x["_id"], "count": x["count"]} for x in cat_agg]

    # Risk breakdown across platform
    risk_agg = list(
        scans_col.aggregate(
            [{"$group": {"_id": "$risk_level", "count": {"$sum": 1}}}]
        )
    )
    risk_map = {x["_id"]: x["count"] for x in risk_agg}
    risk_distribution = [
        {"name": "Low", "value": risk_map.get("Low", 0)},
        {"name": "Medium", "value": risk_map.get("Medium", 0)},
        {"name": "High", "value": risk_map.get("High", 0)},
    ]

    # Map user_id -> user summary for activity display
    user_lookup = {
        str(u["_id"]): {"full_name": u["full_name"], "email": u["email"]}
        for u in users_col.find({}, {"full_name": 1, "email": 1})
    }

    recent_scans_cursor = scans_col.find({}).sort("created_at", DESCENDING).limit(12)
    recent_activities = []
    for doc in recent_scans_cursor:
        uinfo = user_lookup.get(doc["user_id"], {"full_name": "Deleted User", "email": "N/A"})
        recent_activities.append(
            {
                "id": str(doc["_id"]),
                "user_name": uinfo["full_name"],
                "user_email": uinfo["email"],
                "scan_type": doc["scan_type"],
                "preview": doc.get("content_preview")
                or mask_sensitive_preview(doc.get("scanned_content", "")),
                "prediction": doc["prediction"],
                "risk_score": doc["risk_score"],
                "risk_level": doc["risk_level"],
                "category": doc.get("category", "Legitimate"),
                "created_at": doc["created_at"],
            }
        )

    return {
        "stats": {
            "total_users": total_users,
            "total_scans": total_scans,
            "total_scams_detected": total_scams_detected,
            "total_reported_scams": total_reported_scams,
            "pending_reports": pending_reports,
            "total_feedback": total_feedback,
        },
        "category_analytics": category_analytics,
        "risk_distribution": risk_distribution,
        "recent_activities": recent_activities,
    }


@router.get("/users")
def list_all_users(
    search: Optional[str] = Query(None, max_length=120),
    admin_user: Dict[str, Any] = Depends(require_admin),
):
    """List all registered users with their scan and report counts."""
    users_col = get_users_collection()
    scans_col = get_scan_history_collection()
    reports_col = get_scam_reports_collection()

    query: Dict[str, Any] = {}
    if search and search.strip():
        pattern = {"$regex": search.strip(), "$options": "i"}
        query["$or"] = [{"full_name": pattern}, {"email": pattern}]

    scan_counts = {
        x["_id"]: x["count"]
        for x in scans_col.aggregate([{"$group": {"_id": "$user_id", "count": {"$sum": 1}}}])
    }
    report_counts = {
        x["_id"]: x["count"]
        for x in reports_col.aggregate([{"$group": {"_id": "$user_id", "count": {"$sum": 1}}}])
    }

    result = []
    for u in users_col.find(query).sort("created_at", DESCENDING):
        uid = str(u["_id"])
        result.append(
            {
                "id": uid,
                "full_name": u["full_name"],
                "email": u["email"],
                "role": u.get("role", "user"),
                "scan_count": scan_counts.get(uid, 0),
                "report_count": report_counts.get(uid, 0),
                "created_at": u["created_at"],
            }
        )
    return {"users": result, "total": len(result)}


@router.put("/users/{user_id}/role")
def update_user_role(
    user_id: str,
    payload: UpdateUserRoleRequest,
    admin_user: Dict[str, Any] = Depends(require_admin),
):
    """Promote or demote a user role (prevents admin from demoting themselves)."""
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid user ID.")
    if user_id == admin_user["id"] and payload.role != "admin":
        raise HTTPException(
            status_code=400,
            detail="You cannot remove your own administrator privileges.",
        )

    users_col = get_users_collection()
    res = users_col.update_one({"_id": ObjectId(user_id)}, {"$set": {"role": payload.role}})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="User not found.")

    return {"message": f"User role updated to '{payload.role}'.", "user_id": user_id, "role": payload.role}


@router.delete("/users/{user_id}")
def delete_user_account(
    user_id: str,
    admin_user: Dict[str, Any] = Depends(require_admin),
):
    """Delete a user account (prevents self-deletion)."""
    if not ObjectId.is_valid(user_id):
        raise HTTPException(status_code=400, detail="Invalid user ID.")
    if user_id == admin_user["id"]:
        raise HTTPException(status_code=400, detail="You cannot delete your own active admin account.")

    res = get_users_collection().delete_one({"_id": ObjectId(user_id)})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found.")

    return {"message": "User account deleted successfully.", "deleted_id": user_id}


@router.get("/reports")
def list_all_reports(
    status_filter: Optional[str] = Query(None, alias="status"),
    admin_user: Dict[str, Any] = Depends(require_admin),
):
    """List all user-submitted scam reports for administrative review."""
    col = get_scam_reports_collection()
    query: Dict[str, Any] = {}
    if status_filter and status_filter != "All":
        query["status"] = status_filter

    reports = []
    for doc in col.find(query).sort("created_at", DESCENDING):
        reports.append(
            {
                "id": str(doc["_id"]),
                "user_id": doc["user_id"],
                "reporter_name": doc.get("reporter_name", "Unknown"),
                "reporter_email": doc.get("reporter_email", "N/A"),
                "scam_type": doc["scam_type"],
                "message": doc["message"],
                "suspicious_url": doc.get("suspicious_url"),
                "description": doc["description"],
                "additional_details": doc.get("additional_details"),
                "status": doc.get("status", "Pending"),
                "admin_notes": doc.get("admin_notes"),
                "created_at": doc["created_at"],
            }
        )
    return {"reports": reports, "total": len(reports)}


@router.put("/reports/{report_id}")
def update_report_status(
    report_id: str,
    payload: UpdateReportStatusRequest,
    admin_user: Dict[str, Any] = Depends(require_admin),
):
    """Review and update the moderation status and notes of a reported scam."""
    if not ObjectId.is_valid(report_id):
        raise HTTPException(status_code=400, detail="Invalid report ID.")

    col = get_scam_reports_collection()
    update_data: Dict[str, Any] = {"status": payload.status}
    if payload.admin_notes is not None:
        update_data["admin_notes"] = payload.admin_notes.strip()

    res = col.update_one({"_id": ObjectId(report_id)}, {"$set": update_data})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="Scam report not found.")

    doc = col.find_one({"_id": ObjectId(report_id)})
    return {
        "message": f"Report status updated to '{payload.status}'.",
        "report": {
            "id": str(doc["_id"]),
            "status": doc["status"],
            "admin_notes": doc.get("admin_notes"),
        },
    }


@router.delete("/reports/{report_id}")
def delete_report(
    report_id: str,
    admin_user: Dict[str, Any] = Depends(require_admin),
):
    """Delete duplicate or inappropriate scam reports."""
    if not ObjectId.is_valid(report_id):
        raise HTTPException(status_code=400, detail="Invalid report ID.")

    res = get_scam_reports_collection().delete_one({"_id": ObjectId(report_id)})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Scam report not found.")

    return {"message": "Report deleted successfully.", "deleted_id": report_id}
