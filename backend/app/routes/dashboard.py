"""User Dashboard Statistics and Analytics routes powered strictly by live MongoDB aggregations."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Depends
from pymongo import DESCENDING

from app.database.mongodb import get_scan_history_collection
from app.middleware.auth import get_current_user
from app.utils.security import mask_sensitive_preview

router = APIRouter(prefix="/api/dashboard", tags=["User Dashboard"])


@router.get("/stats")
def get_dashboard_stats(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Compute real-time summary statistics from MongoDB ScanHistory for the logged-in user."""
    col = get_scan_history_collection()
    uid = current_user["id"]

    total_scans = col.count_documents({"user_id": uid})
    scams_detected = col.count_documents(
        {"user_id": uid, "prediction": {"$in": ["Scam", "Phishing"]}}
    )
    suspicious_count = col.count_documents(
        {"user_id": uid, "prediction": "Suspicious"}
    )
    safe_messages = col.count_documents(
        {"user_id": uid, "prediction": "Safe"}
    )
    suspicious_urls = col.count_documents(
        {
            "user_id": uid,
            "scan_type": "url",
            "prediction": {"$in": ["Suspicious", "Phishing"]},
        }
    )

    avg_pipeline = [
        {"$match": {"user_id": uid}},
        {"$group": {"_id": None, "avg_risk": {"$avg": "$risk_score"}}},
    ]
    avg_res = list(col.aggregate(avg_pipeline))
    avg_risk_score = round(float(avg_res[0]["avg_risk"]), 1) if avg_res else 0.0

    return {
        "total_scans": total_scans,
        "scams_detected": scams_detected,
        "suspicious_count": suspicious_count,
        "safe_messages": safe_messages,
        "suspicious_urls": suspicious_urls,
        "average_risk_score": avg_risk_score,
    }


@router.get("/analytics")
def get_dashboard_analytics(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Return Recharts-ready analytics datasets aggregated live from MongoDB."""
    col = get_scan_history_collection()
    uid = current_user["id"]

    # 1. Risk Distribution (Low / Medium / High)
    risk_agg = list(
        col.aggregate(
            [
                {"$match": {"user_id": uid}},
                {"$group": {"_id": "$risk_level", "count": {"$sum": 1}}},
            ]
        )
    )
    risk_map = {item["_id"]: item["count"] for item in risk_agg}
    risk_distribution = [
        {"name": "Low Risk", "level": "Low", "value": risk_map.get("Low", 0)},
        {"name": "Medium Risk", "level": "Medium", "value": risk_map.get("Medium", 0)},
        {"name": "High Risk", "level": "High", "value": risk_map.get("High", 0)},
    ]

    # 2. Scam Category Distribution (excluding Legitimate)
    cat_agg = list(
        col.aggregate(
            [
                {"$match": {"user_id": uid, "category": {"$ne": "Legitimate"}}},
                {"$group": {"_id": "$category", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}},
                {"$limit": 10},
            ]
        )
    )
    category_distribution = [
        {"category": item["_id"], "count": item["count"]} for item in cat_agg
    ]

    # 3. Scan Type Overview (message / email / url with safe vs threat split)
    type_agg = list(
        col.aggregate(
            [
                {"$match": {"user_id": uid}},
                {
                    "$group": {
                        "_id": "$scan_type",
                        "total": {"$sum": 1},
                        "threats": {
                            "$sum": {
                                "$cond": [
                                    {"$in": ["$prediction", ["Scam", "Phishing", "Suspicious"]]},
                                    1,
                                    0,
                                ]
                            }
                        },
                        "safe": {
                            "$sum": {
                                "$cond": [{"$eq": ["$prediction", "Safe"]}, 1, 0]
                            }
                        },
                    }
                },
            ]
        )
    )
    type_map = {item["_id"]: item for item in type_agg}
    scan_type_overview = [
        {
            "type": label,
            "total": type_map.get(key, {}).get("total", 0),
            "threats": type_map.get(key, {}).get("threats", 0),
            "safe": type_map.get(key, {}).get("safe", 0),
        }
        for key, label in [("message", "Messages"), ("email", "Emails"), ("url", "URLs")]
    ]

    # 4. Daily Scan Activity (last 14 days, filled with 0s for empty days)
    today = datetime.now(timezone.utc).date()
    start_dt = datetime.combine(today - timedelta(days=13), datetime.min.time(), tzinfo=timezone.utc)
    daily_agg = list(
        col.aggregate(
            [
                {"$match": {"user_id": uid, "created_at": {"$gte": start_dt}}},
                {
                    "$group": {
                        "_id": {
                            "$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}
                        },
                        "total": {"$sum": 1},
                        "scams": {
                            "$sum": {
                                "$cond": [
                                    {"$in": ["$prediction", ["Scam", "Phishing"]]},
                                    1,
                                    0,
                                ]
                            }
                        },
                        "safe": {
                            "$sum": {
                                "$cond": [{"$eq": ["$prediction", "Safe"]}, 1, 0]
                            }
                        },
                    }
                },
                {"$sort": {"_id": 1}},
            ]
        )
    )
    daily_map = {item["_id"]: item for item in daily_agg}
    daily_activity: List[Dict[str, Any]] = []
    for offset in range(13, -1, -1):
        d = today - timedelta(days=offset)
        key = d.isoformat()
        rec = daily_map.get(key, {})
        daily_activity.append(
            {
                "date": d.strftime("%b %d"),
                "iso_date": key,
                "total": rec.get("total", 0),
                "scams": rec.get("scams", 0),
                "safe": rec.get("safe", 0),
            }
        )

    # 5. Recent Scan History (latest 8 scans)
    recent_cursor = col.find({"user_id": uid}).sort("created_at", DESCENDING).limit(8)
    recent_scans = [
        {
            "id": str(doc["_id"]),
            "scan_type": doc["scan_type"],
            "scanned_content_preview": doc.get("content_preview")
            or mask_sensitive_preview(doc.get("scanned_content", "")),
            "prediction": doc["prediction"],
            "risk_score": doc["risk_score"],
            "risk_level": doc["risk_level"],
            "category": doc.get("category", "Legitimate"),
            "created_at": doc["created_at"],
        }
        for doc in recent_cursor
    ]

    return {
        "risk_distribution": risk_distribution,
        "category_distribution": category_distribution,
        "scan_type_overview": scan_type_overview,
        "daily_activity": daily_activity,
        "recent_scans": recent_scans,
    }
