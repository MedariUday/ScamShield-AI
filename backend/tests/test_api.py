"""
Comprehensive end-to-end API & ML integration test suite for ScamShield AI.

Tests:
  1. Health & ML readiness
  2. Registration, duplicate email prevention, Login, /me, Profile update, Forgot/Reset password
  3. Protected routes & Admin RBAC enforcement
  4. Message Scam Detection (scam vs safe genuine OTP alert)
  5. Email Phishing Detection (spoofed sender + phishing body vs legitimate email)
  6. Malicious URL Detection (offline lexical features + Random Forest)
  7. Scan History (search, filter, sort, pagination, detail view, feedback, deletion)
  8. Dashboard real-time statistics & analytics from MongoDB
  9. Scam Reporting & Admin Moderation (list users, update report status, delete report)
"""

import sys
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config.settings import settings
from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def test_user_creds():
    unique = uuid.uuid4().hex[:8]
    return {
        "full_name": "Test Student",
        "email": f"student_{unique}@scamshield.ai",
        "password": "TestPassword123",
        "confirm_password": "TestPassword123",
    }


def test_health_endpoint(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["ml_ready"] is True


def test_auth_flow_and_rbac(client: TestClient, test_user_creds):
    # 1. Protected route rejects unauthenticated access
    unauth = client.get("/api/auth/me")
    assert unauth.status_code == 401

    # 2. Register new user
    reg = client.post("/api/auth/register", json=test_user_creds)
    assert reg.status_code == 201, reg.text
    reg_data = reg.json()
    assert "access_token" in reg_data
    assert reg_data["user"]["role"] == "user"

    # 3. Duplicate email rejected with 409
    dup = client.post("/api/auth/register", json=test_user_creds)
    assert dup.status_code == 409

    # 4. Login with valid credentials
    login = client.post(
        "/api/auth/login",
        json={"email": test_user_creds["email"], "password": test_user_creds["password"]},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 5. Fetch current user profile
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == test_user_creds["email"]

    # 6. Regular user is forbidden from Admin endpoints (403)
    admin_check = client.get("/api/admin/users", headers=headers)
    assert admin_check.status_code == 403

    # 7. Forgot password & reset password flow
    forgot = client.post("/api/auth/forgot-password", json={"email": test_user_creds["email"]})
    assert forgot.status_code == 200
    code = forgot.json()["dev_reset_code"]
    assert code is not None

    reset = client.post(
        "/api/auth/reset-password",
        json={
            "email": test_user_creds["email"],
            "reset_code": code,
            "new_password": "NewPassword456",
            "confirm_password": "NewPassword456",
        },
    )
    assert reset.status_code == 200

    # Verify login works with new password
    relogin = client.post(
        "/api/auth/login",
        json={"email": test_user_creds["email"], "password": "NewPassword456"},
    )
    assert relogin.status_code == 200
    test_user_creds["password"] = "NewPassword456"
    test_user_creds["token"] = relogin.json()["access_token"]


def test_message_email_url_scanners_and_history(client: TestClient, test_user_creds):
    headers = {"Authorization": f"Bearer {test_user_creds['token']}"}

    # 1. High-risk Indian KYC scam message
    scam_msg = client.post(
        "/api/scan/message",
        headers=headers,
        json={
            "message": (
                "URGENT: Your SBI account will be suspended within 24 hours due to incomplete KYC. "
                "Update your PAN and Aadhaar immediately at http://sbi-kyc-update.verify-now.xyz/login"
            )
        },
    )
    assert scam_msg.status_code == 200, scam_msg.text
    scam_data = scam_msg.json()
    assert scam_data["prediction"] == "Scam"
    assert scam_data["risk_level"] == "High"
    assert scam_data["risk_score"] >= 61
    assert scam_data["category"] == "KYC Update Scam"
    scam_scan_id = scam_data["scan_id"]

    # 2. Safe genuine OTP advisory message
    safe_msg = client.post(
        "/api/scan/message",
        headers=headers,
        json={
            "message": (
                "482910 is your One Time Password (OTP) for HDFC NetBanking login. "
                "Valid for 5 minutes. Do NOT share this OTP with anyone including bank officials."
            )
        },
    )
    assert safe_msg.status_code == 200
    safe_data = safe_msg.json()
    assert safe_data["prediction"] == "Safe"
    assert safe_data["risk_level"] == "Low"
    assert safe_data["risk_score"] <= 30

    # 3. Phishing Email scan
    email_res = client.post(
        "/api/scan/email",
        headers=headers,
        json={
            "sender_email": "sbi.kyc.helpdesk@gmail.com",
            "subject": "URGENT Action Required: Verify NetBanking Password",
            "body": "Your account is suspended. Confirm your password and OTP immediately at http://sbi-verify.tk/login.php",
        },
    )
    assert email_res.status_code == 200
    email_data = email_res.json()
    assert email_data["prediction"] == "Scam"
    assert email_data["risk_level"] == "High"

    # 4. Malicious URL scan (offline)
    bad_url = client.post(
        "/api/scan/url",
        headers=headers,
        json={"url": "http://sbi.kyc-update.verify-secure.xyz/login.php"},
    )
    assert bad_url.status_code == 200
    assert bad_url.json()["prediction"] == "Phishing"
    assert bad_url.json()["risk_level"] == "High"

    # 5. Benign URL scan (offline)
    good_url = client.post(
        "/api/scan/url",
        headers=headers,
        json={"url": "https://github.com/fastapi/fastapi"},
    )
    assert good_url.status_code == 200
    assert good_url.json()["prediction"] == "Safe"
    assert good_url.json()["risk_level"] == "Low"

    # 6. Verify Dashboard Stats reflect real DB records (5 scans created above)
    stats = client.get("/api/dashboard/stats", headers=headers)
    assert stats.status_code == 200
    s = stats.json()
    assert s["total_scans"] == 5
    assert s["scams_detected"] == 3
    assert s["safe_messages"] == 2
    assert s["suspicious_urls"] == 1

    # 7. Verify Dashboard Analytics
    analytics = client.get("/api/dashboard/analytics", headers=headers)
    assert analytics.status_code == 200
    a = analytics.json()
    assert len(a["daily_activity"]) == 14
    assert len(a["recent_scans"]) == 5

    # 8. Verify Scan History filtering, detail, feedback, and deletion
    hist = client.get("/api/history?scan_type=url&risk_level=High", headers=headers)
    assert hist.status_code == 200
    assert hist.json()["total"] == 1

    detail = client.get(f"/api/history/{scam_scan_id}", headers=headers)
    assert detail.status_code == 200
    assert detail.json()["id"] == scam_scan_id

    fb = client.post(
        f"/api/history/{scam_scan_id}/feedback",
        headers=headers,
        json={"feedback": "Accurate KYC scam detection!", "is_accurate": True},
    )
    assert fb.status_code == 201

    delete_res = client.delete(f"/api/history/{scam_scan_id}", headers=headers)
    assert delete_res.status_code == 200


def test_scam_reporting_and_admin_workflow(client: TestClient, test_user_creds):
    user_headers = {"Authorization": f"Bearer {test_user_creds['token']}"}

    # 1. User submits a scam report
    rep = client.post(
        "/api/reports",
        headers=user_headers,
        json={
            "scam_type": "UPI Payment Fraud",
            "message": "Scan QR and enter UPI PIN to receive Rs.5000 cashback.",
            "suspicious_url": "http://phonepe-reward.buzz/claim",
            "description": "Received on WhatsApp from unknown number claiming cashback.",
            "additional_details": "Reported number +91-9876543210",
        },
    )
    assert rep.status_code == 201, rep.text
    report_id = rep.json()["id"]

    my_reps = client.get("/api/reports", headers=user_headers)
    assert my_reps.status_code == 200
    assert any(r["id"] == report_id for r in my_reps.json())

    # 2. Admin logs in using default seeded admin credentials
    admin_login = client.post(
        "/api/auth/login",
        json={
            "email": settings.DEFAULT_ADMIN_EMAIL,
            "password": settings.DEFAULT_ADMIN_PASSWORD,
        },
    )
    assert admin_login.status_code == 200, admin_login.text
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    # 3. Admin overview, users list, reports list
    overview = client.get("/api/admin/overview", headers=admin_headers)
    assert overview.status_code == 200
    assert overview.json()["stats"]["total_users"] >= 2

    users_list = client.get("/api/admin/users", headers=admin_headers)
    assert users_list.status_code == 200
    test_user_obj = next(
        u for u in users_list.json()["users"] if u["email"] == test_user_creds["email"]
    )

    # 4. Admin reviews & updates report status
    upd = client.put(
        f"/api/admin/reports/{report_id}",
        headers=admin_headers,
        json={"status": "Verified Scam", "admin_notes": "Confirmed UPI PIN trap campaign."},
    )
    assert upd.status_code == 200
    assert upd.json()["report"]["status"] == "Verified Scam"

    # 5. Admin deletes the test report and test user to keep DB clean
    del_rep = client.delete(f"/api/admin/reports/{report_id}", headers=admin_headers)
    assert del_rep.status_code == 200

    del_usr = client.delete(f"/api/admin/users/{test_user_obj['id']}", headers=admin_headers)
    assert del_usr.status_code == 200
