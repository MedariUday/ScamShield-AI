"""Scanning API routes for Messages, Emails, Malicious URLs, Examples, and Model Metrics."""

import json
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException

from app.config.settings import settings
from app.middleware.auth import get_current_user
from app.schemas.scan import (
    EmailScanRequest,
    MessageScanRequest,
    ScanAnalysisResponse,
    UrlScanRequest,
)
from app.services.scanner_service import scan_email, scan_message, scan_url

router = APIRouter(prefix="/api/scan", tags=["Threat Scanners"])


@router.post("/message", response_model=ScanAnalysisResponse)
def analyze_message(
    payload: MessageScanRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Analyze an SMS, WhatsApp, or suspicious text message using ML + Risk Engine."""
    try:
        result = scan_message(current_user["id"], payload.message)
        return ScanAnalysisResponse(**result)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.post("/email", response_model=ScanAnalysisResponse)
def analyze_email(
    payload: EmailScanRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Analyze an email's sender, subject, body, and embedded links offline."""
    try:
        result = scan_email(
            current_user["id"],
            payload.sender_email,
            payload.subject,
            payload.body,
        )
        return ScanAnalysisResponse(**result)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.post("/url", response_model=ScanAnalysisResponse)
def analyze_url(
    payload: UrlScanRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Analyze a URL 100% offline using lexical features + trained Random Forest."""
    try:
        result = scan_url(current_user["id"], payload.url)
        return ScanAnalysisResponse(**result)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("/examples")
def get_scan_examples(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Return curated Indian & global example inputs for testing all three scanners."""
    return {
        "messages": [
            {
                "label": "SBI KYC Freeze Scam (India)",
                "type": "scam",
                "text": "URGENT: Your SBI YONO account will be suspended within 24 hours due to incomplete KYC. Update your PAN and Aadhaar immediately at http://sbi-kyc-update.verify-now.xyz/login",
            },
            {
                "label": "UPI Cashback PIN Trap (India)",
                "type": "scam",
                "text": "Congratulations! You received Rs.4,999 cashback on PhonePe. Accept the UPI collect request and enter your 4-digit UPI PIN at http://phonepe-reward-claim.buzz/upi to credit money.",
            },
            {
                "label": "WhatsApp Fake Job Offer",
                "type": "scam",
                "text": "Work from home part-time job! Earn Rs.3000 to Rs.8000 daily by liking YouTube videos. Pay Rs.1500 registration fee and join our Telegram group: http://amazon-wfh-jobs.site/register",
            },
            {
                "label": "Genuine Bank OTP Alert (Safe)",
                "type": "safe",
                "text": "482910 is your One Time Password (OTP) for HDFC NetBanking login. Valid for 5 minutes. Do NOT share this OTP with anyone including bank officials.",
            },
            {
                "label": "Normal Personal Message (Safe)",
                "type": "safe",
                "text": "Hey, are we still meeting at 5 PM near the college library to review our B.Tech project presentation slides?",
            },
        ],
        "emails": [
            {
                "label": "Fake Bank KYC Suspension",
                "sender_email": "sbi.kyc.helpdesk@gmail.com",
                "subject": "URGENT Action Required: Your SBI NetBanking KYC Suspended",
                "body": "Dear Customer, Your SBI account e-KYC verification has expired today. Failure to update your PAN and Aadhaar within 24 hours will permanently block your account. Verify credentials now at http://sbi-kyc-update.verify-now.xyz/login",
            },
            {
                "label": "Microsoft 365 Phishing",
                "sender_email": "security-alert@microsoft-365-auth.tk",
                "subject": "Unusual Sign-in Activity Detected - Verify Password Immediately",
                "body": "We detected an unauthorized sign-in attempt on your mailbox. Confirm your current password immediately at http://microsoft-365-auth.tk/signin or your account will be locked.",
            },
            {
                "label": "Genuine Project Meeting Email",
                "sender_email": "advisor@university.edu",
                "subject": "Final Year Project Review Schedule - Friday",
                "body": "Hi team, Please upload your final presentation deck to the student portal before Friday 4 PM. Let me know if you need any guidance before the demo.",
            },
        ],
        "urls": [
            {"label": "SBI KYC Phishing Domain", "url": "http://sbi.kyc-update.verify-secure.xyz/login.php"},
            {"label": "Raw IP Credential Harvester", "url": "http://192.168.45.12:8080/hdfc/netbanking/verify.php?session=98234"},
            {"label": "Shortened Suspicious Link", "url": "http://bit.ly/3xKycVerify"},
            {"label": "Official SBI Portal (Safe)", "url": "https://onlinesbi.sbi"},
            {"label": "Official GitHub (Safe)", "url": "https://github.com/fastapi/fastapi"},
        ],
    }


@router.get("/model-metrics")
def get_model_metrics(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Return actual ML model evaluation metrics generated during training."""
    eval_dir = settings.ML_EVAL_DIR
    result: Dict[str, Any] = {}
    for key, filename in [
        ("message_models", "message_model_evaluation.json"),
        ("url_models", "url_model_evaluation.json"),
        ("eda", "eda_report.json"),
    ]:
        fpath = eval_dir / filename
        if fpath.exists():
            with fpath.open("r", encoding="utf-8") as f:
                result[key] = json.load(f)
        else:
            result[key] = None
    return result
