# ScamShield AI — Project Documentation

## 1. Executive Summary
**ScamShield AI** is a full-stack, AI-powered cybersecurity web platform developed as a final-year B.Tech major project. It detects online scams, phishing SMS/WhatsApp messages, fraudulent emails, and malicious URLs in real time by combining trained Machine Learning models, offline lexical URL analysis, and an explainable centralized risk engine.

---

## 2. System Architecture

```
┌───────────────────────────┐        HTTPS / REST (JWT)       ┌──────────────────────────────┐
│   React + Vite Frontend   │ ──────────────────────────────► │     FastAPI REST Backend     │
│ Tailwind CSS + Recharts   │ ◄────────────────────────────── │  Pydantic + RBAC + Risk AI   │
└───────────────────────────┘         JSON Responses          └───────┬──────────────┬───────┘
                                                                      │              │
                                                      PyMongo Driver  │              │ Joblib Inference
                                                                      ▼              ▼
                                                           ┌────────────────┐  ┌─────────────────────┐
                                                           │    MongoDB     │  │  Scikit-learn ML    │
                                                           │ Users          │  │ TF-IDF + LogReg     │
                                                           │ ScanHistory    │  │ NB / SVM Comparison │
                                                           │ ScamReports    │  │ Category Classifier │
                                                           │ Feedback       │  │ URL Random Forest   │
                                                           └────────────────┘  └─────────────────────┘
```

### Module Breakdown
1. **Authentication & RBAC Module (`backend/app/routes/auth.py`, `middleware/auth.py`)**:
   - Bcrypt password hashing (12 rounds with per-password salt).
   - Signed HS256 JWT access tokens with expiry enforcement.
   - Duplicate email prevention via MongoDB unique index + application check.
   - Two roles: `user` and `admin`, with strict `require_admin` dependency guarding all `/api/admin/*` endpoints.
   - Complete Forgot Password & Reset Password flow using time-limited TTL tokens in MongoDB.

2. **Machine Learning Pipeline (`machine_learning/`)**:
   - **Text Preprocessing (`preprocessing/text_preprocessor.py`)**: Lowercasing, semantic entity tokenization (`token_upi_id`, `token_url_link`, `token_email_addr`, `token_money_amount`, `token_phone_num`, `token_num_code`), punctuation cleaning, NLTK stopword removal (preserving critical negation terms like *"not"*, *"never"*, *"don't"*), and Porter stemming.
   - **Message & Email Classification (`train_message_model.py`)**:
     - TF-IDF Vectorizer (unigrams + bigrams, sublinear TF).
     - Primary model: **Logistic Regression** (`class_weight="balanced"`).
     - Baseline model: **Multinomial Naive Bayes**.
     - Comparison model: **Calibrated Linear SVM**.
     - Multi-class **Scam Category Classifier** covering 10 Indian & global threat categories.
   - **Offline Malicious URL Classification (`preprocessing/url_feature_extractor.py`, `train_url_model.py`)**:
     - Extracts **24 offline lexical & structural features** (URL length, hostname/path/query length, dots, hyphens, underscores, slashes, `@` symbol, special chars, digits, digit ratio, IP host detection, HTTPS usage, double-slash redirects, subdomain count, URL shortener detection, suspicious keyword count, risky TLD detection, brand impersonation check, Shannon entropy, non-standard port).
     - **Security Guarantee**: Zero outbound network requests are made to scanned URLs.
     - Primary model: **Random Forest Classifier** (200 trees, `max_depth=14`), compared against Logistic Regression and RBF SVM.

3. **Centralized AI Risk Analysis Engine (`backend/app/services/risk_engine.py`)**:
   - Combines raw ML class probability with keyword/social-engineering rules, email sender spoofing checks, and offline embedded URL inspection.
   - Applies safe-context dampening for legitimate bank OTP advisories (*"Do NOT share this OTP with anyone"*).
   - Maps composite threat scores to standardized risk bands:
     - **0–30**: Low Risk (`Safe`)
     - **31–60**: Medium Risk (`Suspicious`)
     - **61–100**: High Risk (`Scam` / `Phishing`)
   - Explicitly separates **Raw ML Probability**, **Model Boundary Certainty**, and **Composite Risk Score** so uncalibrated model probabilities are never misrepresented as 100% certainty.

4. **Database Design (`backend/app/database/mongodb.py`)**:
   - `Users`: `_id`, `full_name`, `email` (unique index), `password_hash`, `role`, `created_at`
   - `ScanHistory`: `_id`, `user_id`, `scan_type`, `scanned_content`, `content_preview`, `prediction`, `risk_score`, `risk_level`, `ml_probability`, `confidence_score`, `category`, `suspicious_keywords`, `rule_indicators`, `explanation`, `recommendations`, `details`, `created_at`
   - `ScamReports`: `_id`, `user_id`, `reporter_name`, `reporter_email`, `scam_type`, `message`, `suspicious_url`, `description`, `additional_details`, `status`, `admin_notes`, `created_at`
   - `Feedback`: `_id`, `user_id`, `scan_id`, `feedback`, `is_accurate`, `created_at`
   - `PasswordResets`: `_id`, `email`, `code_hash`, `expires_at` (TTL index), `created_at`

---

## 3. Machine Learning Evaluation Results

> **Dataset Limitation Disclosure**: The models are trained and evaluated on curated academic demonstration datasets (`messages_dataset.csv`: 596 balanced samples across 10 scam categories + legitimate messages; `urls_dataset.csv`: 700 balanced benign and phishing URLs) using an 80/20 stratified train/test split. Reported metrics reflect performance on this curated corpus and should not be interpreted as production-scale threat-feed benchmarks without external real-world validation.

### Message Classification (Held-Out Test Split: 120 Samples)
| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression (Primary)** | 95.83% | 92.31% | 100.00% | 96.00% | 0.9989 |
| Multinomial Naive Bayes (Baseline) | 96.67% | 93.75% | 100.00% | 96.77% | 0.9981 |
| Calibrated Linear SVM (Comparison) | 97.50% | 95.24% | 100.00% | 97.56% | 0.9989 |
| Scam Category Classifier (10 classes) | 98.33% | — | — | 98.32% (Macro) | — |

### Offline Malicious URL Classification (Held-Out Test Split: 140 Samples)
| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Random Forest (Primary)** | 100.00% | 100.00% | 100.00% | 100.00% | 1.0000 |
| Logistic Regression (Baseline) | 100.00% | 100.00% | 100.00% | 100.00% | 1.0000 |
| RBF SVM (Comparison) | 100.00% | 100.00% | 100.00% | 100.00% | 1.0000 |

Full JSON evaluation artifacts and confusion matrices are stored in `machine_learning/evaluation/` and surfaced live inside the application's **ML Model Metrics** page.
