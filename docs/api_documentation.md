# ScamShield AI — REST API Documentation

**Base URL**: `http://localhost:8000`  
**Interactive Swagger UI**: `http://localhost:8000/docs`  
**ReDoc**: `http://localhost:8000/redoc`

All protected endpoints require the HTTP header:
```http
Authorization: Bearer <jwt_access_token>
```

---

## 1. Health Endpoints

| Method | Endpoint | Auth | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/` | Public | Service info and ML preload status |
| `GET` | `/api/health` | Public | Health check for backend, DB name, and ML readiness |

---

## 2. Authentication & Profile (`/api/auth`)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/auth/register` | Public | Register a new `user` account (`full_name`, `email`, `password`, `confirm_password`) |
| `POST` | `/api/auth/login` | Public | Authenticate user and receive JWT token (`email`, `password`) |
| `GET` | `/api/auth/me` | User | Fetch current authenticated user profile |
| `PUT` | `/api/auth/profile` | User | Update `full_name` and/or rotate password (`current_password`, `new_password`) |
| `POST` | `/api/auth/forgot-password` | Public | Generate 15-minute password recovery code (`email`) |
| `POST` | `/api/auth/reset-password` | Public | Verify recovery code and reset password (`email`, `reset_code`, `new_password`, `confirm_password`) |

---

## 3. Threat Scanners (`/api/scan`)

| Method | Endpoint | Auth | Request Body |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/scan/message` | User | `{ "message": "string" }` |
| `POST` | `/api/scan/email` | User | `{ "sender_email": "string", "subject": "string", "body": "string" }` |
| `POST` | `/api/scan/url` | User | `{ "url": "string" }` |
| `GET` | `/api/scan/examples` | User | Curated Indian & global test examples |
| `GET` | `/api/scan/model-metrics` | User | Trained ML model evaluation metrics & EDA JSON |

### Standard Scan Response (`ScanAnalysisResponse`)
```json
{
  "scan_id": "6758a1f2...",
  "scan_type": "message",
  "prediction": "Scam",
  "risk_score": 89,
  "risk_level": "High",
  "ml_probability": 0.9412,
  "confidence_score": 88.2,
  "confidence_note": "Model boundary certainty is 88.2% (raw ML scam probability: 94.1%). Risk score combines ML probability with rule-based and offline URL indicators.",
  "category": "KYC Update Scam",
  "suspicious_keywords": ["urgent", "kyc", "pan card", "aadhaar"],
  "rule_indicators": ["Account suspension threat", "KYC verification lure"],
  "explanation": "Classified as Scam (Risk Score: 89/100)...",
  "recommendations": ["Do NOT click embedded links...", "..."],
  "details": { "...": "..." },
  "created_at": "2026-12-10T14:00:00Z"
}
```

---

## 4. Scan History & Feedback (`/api/history`)

| Method | Endpoint | Auth | Query / Body |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/history` | User | Query: `search`, `scan_type` (`message`/`email`/`url`), `risk_level` (`Low`/`Medium`/`High`), `sort` (`asc`/`desc`), `page`, `limit` |
| `GET` | `/api/history/{scan_id}` | User | Returns full stored scan analysis report |
| `DELETE` | `/api/history/{scan_id}` | User | Permanently deletes a scan record owned by the user |
| `POST` | `/api/history/{scan_id}/feedback` | User | Body: `{ "feedback": "string", "is_accurate": true }` |

---

## 5. Community Scam Reports (`/api/reports`)

| Method | Endpoint | Auth | Request Body |
| :--- | :--- | :---: | :--- |
| `POST` | `/api/reports` | User | `{ "scam_type", "message", "suspicious_url?", "description", "additional_details?" }` |
| `GET` | `/api/reports` | User | Lists reports submitted by the authenticated user |

---

## 6. User Dashboard (`/api/dashboard`)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/dashboard/stats` | User | Live counts: `total_scans`, `scams_detected`, `safe_messages`, `suspicious_urls`, `average_risk_score` |
| `GET` | `/api/dashboard/analytics` | User | Recharts datasets: `risk_distribution`, `category_distribution`, `scan_type_overview`, `daily_activity` (14d), `recent_scans` |

---

## 7. Admin Management (`/api/admin`) — Admin Role Required (`403` for non-admin)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/admin/overview` | Admin | Platform-wide KPIs, scam category analytics, and recent user activities |
| `GET` | `/api/admin/users` | Admin | List registered users with scan/report counts (supports `?search=`) |
| `PUT` | `/api/admin/users/{user_id}/role` | Admin | Update user role (`{ "role": "user" \| "admin" }`) |
| `DELETE` | `/api/admin/users/{user_id}` | Admin | Delete user account |
| `GET` | `/api/admin/reports` | Admin | List all scam reports (supports `?status=Pending`) |
| `PUT` | `/api/admin/reports/{report_id}` | Admin | Review/update report status (`Pending`, `Under Review`, `Verified Scam`, `Rejected`) and `admin_notes` |
| `DELETE` | `/api/admin/reports/{report_id}` | Admin | Delete duplicate or invalid scam reports |
