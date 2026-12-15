"""
Scanner Service bridging FastAPI routes, ML Prediction Service, AI Risk Engine,
and MongoDB ScanHistory persistence.
"""

import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from app.config.settings import PROJECT_ROOT, settings
from app.database.mongodb import get_scan_history_collection
from app.services.risk_engine import (
    analyze_email_risk,
    analyze_message_risk,
    analyze_url_risk,
)
from app.utils.security import mask_sensitive_preview

# Ensure project root is importable for machine_learning package
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from machine_learning.prediction_service import MLPredictionService
from machine_learning.preprocessing.text_preprocessor import extract_urls_from_text

ml_service = MLPredictionService(models_dir=settings.ML_MODELS_DIR)


def _persist_scan(
    user_id: str,
    scan_type: str,
    scanned_content: str,
    result: Dict[str, Any],
) -> Dict[str, Any]:
    """Save a completed scan record to MongoDB ScanHistory and attach scan_id + created_at."""
    now = datetime.now(timezone.utc)
    doc = {
        "user_id": user_id,
        "scan_type": scan_type,
        "scanned_content": scanned_content,
        "content_preview": mask_sensitive_preview(scanned_content),
        "prediction": result["prediction"],
        "risk_score": result["risk_score"],
        "risk_level": result["risk_level"],
        "ml_probability": result["ml_probability"],
        "confidence_score": result["confidence_score"],
        "confidence_note": result["confidence_note"],
        "category": result["category"],
        "suspicious_keywords": result["suspicious_keywords"],
        "rule_indicators": result["rule_indicators"],
        "explanation": result["explanation"],
        "recommendations": result["recommendations"],
        "details": result["details"],
        "created_at": now,
    }
    inserted = get_scan_history_collection().insert_one(doc)
    return {
        "scan_id": str(inserted.inserted_id),
        "scan_type": scan_type,
        **result,
        "created_at": now,
    }


def _evaluate_embedded_urls(text: str) -> List[Dict[str, Any]]:
    """Extract and analyze any embedded URLs offline using the URL Random Forest."""
    urls = extract_urls_from_text(text)[:5]  # Cap at 5 embedded URLs per scan
    results: List[Dict[str, Any]] = []
    for raw_url in urls:
        try:
            url_ml = ml_service.predict_url(raw_url)
            url_risk = analyze_url_risk(raw_url, url_ml)
            results.append(
                {
                    "url": raw_url,
                    "prediction": url_risk["prediction"],
                    "risk_score": url_risk["risk_score"],
                    "risk_level": url_risk["risk_level"],
                    "reasons": url_risk["rule_indicators"][:3],
                }
            )
        except Exception:
            continue
    return results


def scan_message(user_id: str, message: str) -> Dict[str, Any]:
    """Run ML + rule analysis on SMS/WhatsApp/text message and save to MongoDB."""
    ml_result = ml_service.predict_message(message)
    embedded_urls = _evaluate_embedded_urls(message)
    analysis = analyze_message_risk(message, ml_result, embedded_urls)
    return _persist_scan(user_id, "message", message, analysis)


def scan_email(user_id: str, sender_email: str, subject: str, body: str) -> Dict[str, Any]:
    """Run ML + phishing rules on email sender, subject, and body and save to MongoDB."""
    combined = f"{subject}\n{body}"
    ml_result = ml_service.predict_message(combined)
    embedded_urls = _evaluate_embedded_urls(body)
    analysis = analyze_email_risk(sender_email, subject, body, ml_result, embedded_urls)
    stored_content = f"From: {sender_email} | Subject: {subject} | {body}"
    return _persist_scan(user_id, "email", stored_content, analysis)


def scan_url(user_id: str, raw_url: str) -> Dict[str, Any]:
    """Run offline lexical extraction + Random Forest on URL and save to MongoDB."""
    url_ml = ml_service.predict_url(raw_url)
    analysis = analyze_url_risk(raw_url, url_ml)
    return _persist_scan(user_id, "url", raw_url, analysis)
