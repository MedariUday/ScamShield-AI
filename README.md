# ScamShield AI
### AI-Powered Online Scam, Phishing Message, Fraudulent Email & Malicious URL Detection Platform

ScamShield AI is a full-stack cybersecurity SaaS web application built as a final-year B.Tech major project. It integrates trained Scikit-learn Machine Learning models, an explainable centralized AI Risk Analysis Engine, MongoDB persistence, JWT + Role-Based Access Control (RBAC), interactive Recharts analytics, and a modern dark cybersecurity interface.

---

## Key Features

- **Scam Message Scanner**: NLP preprocessing + TF-IDF + Logistic Regression (with Naive Bayes & SVM reference) detects SMS, WhatsApp, and social-engineering scams including Indian UPI, KYC, Aadhaar/PAN, OTP, and fake job frauds.
- **Email Phishing Scanner**: Evaluates sender domain spoofing, free-webmail impersonation, urgent credential lures, and embedded links offline without opening links or downloading attachments.
- **100% Offline Malicious URL Scanner**: Extracts 24 lexical & structural URL features (length, dots, special characters, IP hostnames, HTTPS, subdomains, shorteners, Shannon entropy, brand impersonation) and classifies via a trained Random Forest model without ever visiting target URLs.
- **Centralized AI Risk Analysis Engine**: Computes a composite `0–100` Risk Score (`Low 0–30`, `Medium 31–60`, `High 61–100`), classifies threats into 10 scam categories, and clearly distinguishes raw ML probability / model boundary certainty from composite risk.
- **Live Analytics Dashboard**: Real-time MongoDB aggregations powering KPI cards, 14-day Daily Scan Activity area charts, Risk Distribution donut charts, Scam Category bar charts, and Recent Scan History.
- **Scan History & Feedback**: Full-text search, scan type & risk level filters, date sorting, pagination, detailed modal reports, user feedback recording, and deletion.
- **Community Scam Reporting & Admin Console**: Users report scams; authorized Administrators review, update moderation statuses (`Pending` / `Under Review` / `Verified Scam` / `Rejected`), manage users/roles, and view platform-wide threat analytics.
- **ML Model Transparency Page**: Displays live Scikit-learn evaluation metrics (Accuracy, Precision, Recall, F1, ROC-AUC, Confusion Matrices, Feature Importances) directly from training outputs.

---

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, Vite, JavaScript, Tailwind CSS, React Router DOM, Axios, Recharts, Lucide React |
| **Backend** | Python 3.13, FastAPI, Pydantic v2, Uvicorn, PyJWT, bcrypt, python-dotenv |
| **Database** | MongoDB, PyMongo (indexed collections: `Users`, `ScanHistory`, `ScamReports`, `Feedback`, `PasswordResets`) |
| **Machine Learning** | Scikit-learn, Pandas, NumPy, NLTK, TF-IDF, Logistic Regression, Naive Bayes, SVM, Random Forest, Joblib |

---

## Project Structure

```text
Scamshield AI/
├── frontend/
│   ├── src/
│   │   ├── components/       # Logo, ProtectedRoute, RiskGauge, ScanResultCard, Skeleton
│   │   ├── context/          # AuthContext, ToastContext
│   │   ├── layouts/          # Collapsible DashboardLayout
│   │   ├── pages/            # Landing, Login, Register, ForgotPassword, Dashboard,
│   │   │                     # Message/Email/URL Scanners, History, Report, MLInsights, Profile, Admin
│   │   └── services/         # Axios API client with JWT interceptors
│   ├── public/
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── config/           # Environment settings loader
│   │   ├── database/         # MongoDB connection, indexes, default admin seeding
│   │   ├── middleware/       # JWT auth & Admin RBAC dependencies
│   │   ├── models/           # Domain constants & scam categories
│   │   ├── routes/           # auth, scan, history, reports, dashboard, admin
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── services/         # Centralized Risk Engine & Scanner orchestrator
│   │   ├── utils/            # bcrypt hashing, JWT helpers, sensitive preview masking
│   │   └── main.py           # FastAPI entry point & centralized error handling
│   ├── tests/
│   │   └── test_api.py       # End-to-end API & ML integration test suite
│   └── requirements.txt
├── machine_learning/
│   ├── datasets/             # Curated labeled message & URL demonstration CSVs
│   ├── preprocessing/        # NLTK text preprocessor & 24-feature offline URL extractor
│   ├── training/             # Dataset builder & Exploratory Data Analysis (EDA)
│   ├── models/               # Serialized .joblib models & TF-IDF vectorizers
│   ├── evaluation/           # Held-out JSON evaluation metrics & EDA report
│   ├── train_message_model.py
│   └── train_url_model.py
├── docs/
│   ├── project_documentation.md
│   └── api_documentation.md
├── .env.example
├── .gitignore
└── README.md
```

---

## Installation & Execution Guide

### Prerequisites
- **Python 3.10+** (verified on Python 3.13)
- **Node.js 18+** & **npm**
- **MongoDB Community Server** running locally on `127.0.0.1:27017`

### 1. Environment Configuration
Copy `.env.example` to `backend/.env` (already preconfigured for local development):
```bash
cp .env.example backend/.env
```

### 2. Python Virtual Environment & Dependencies
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

### 3. Train & Evaluate Machine Learning Models
```powershell
.\.venv\Scripts\python.exe machine_learning\training\dataset_builder.py
.\.venv\Scripts\python.exe machine_learning\train_message_model.py
.\.venv\Scripts\python.exe machine_learning\train_url_model.py
.\.venv\Scripts\python.exe -m machine_learning.training.eda
```

### 4. Start FastAPI Backend
```powershell
cd backend
..\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Docs (Swagger UI): `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/api/health`

### 5. Start React Frontend
In a second terminal:
```powershell
cd frontend
npm install
npm run dev
```
- Web App: `http://localhost:5173`

### Default Demo Admin Account
Automatically seeded on first startup (configurable via `.env`):
- **Email**: `admin@scamshield.ai`
- **Password**: `Admin@ScamShield123`

---

## Running Automated Tests

Run the end-to-end backend + MongoDB + ML integration test suite:
```powershell
.\.venv\Scripts\pytest.exe backend\tests\test_api.py -v
```

Build the frontend production bundle:
```powershell
cd frontend
npm run build
```

---

## Security & Academic Integrity Notes
- Passwords are never stored in plain text (`bcrypt` with 12 salt rounds).
- Scanned URLs and email links are analyzed **100% offline**; the server never visits suspicious links or downloads attachments.
- All dashboard metrics come directly from MongoDB aggregation queries (zero hardcoded stats).
- ML evaluation metrics reflect real held-out splits on the curated academic demonstration datasets documented in [`docs/project_documentation.md`](docs/project_documentation.md).
