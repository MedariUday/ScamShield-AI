"""
Centralized AI Risk Analysis Engine for ScamShield AI.

Combines:
  1. Trained Machine Learning model probability (Logistic Regression / Random Forest)
  2. Suspicious keyword & social-engineering phrase detection
  3. Offline URL feature & threat analysis (never opens URLs)
  4. Rule-based security heuristics (sender spoofing, OTP solicitation, UPI PIN traps)

Risk Band Mapping:
  - 0–30  : Low Risk    -> Safe
  - 31–60 : Medium Risk -> Suspicious
  - 61–100: High Risk   -> Scam (Message/Email) or Phishing (URL)

Calibration Note:
  `ml_probability` is the raw class probability from Scikit-learn `predict_proba`.
  `confidence_score` indicates the classifier's distance from its decision boundary
  (0–100%), NOT a statistical guarantee of ground-truth certainty.
  `risk_score` is a composite threat index combining ML + rules + URL signals.
"""

import re
from typing import Any, Dict, List, Optional, Tuple

from app.models.constants import SCAM_CATEGORIES

# Keyword dictionary grouped by threat signal with weights
SUSPICIOUS_KEYWORDS: Dict[str, Tuple[str, int]] = {
    # Urgency & Fear
    "urgent": ("Urgency pressure", 6),
    "immediately": ("Urgency pressure", 6),
    "within 24 hours": ("Artificial deadline", 10),
    "within 2 hours": ("Artificial deadline", 12),
    "account will be suspended": ("Account suspension threat", 16),
    "account suspended": ("Account suspension threat", 14),
    "permanently blocked": ("Account lockout threat", 14),
    "disconnected": ("Service disconnection threat", 12),
    "legal notice": ("Legal intimidation", 12),
    "arrest": ("Legal intimidation", 14),
    # KYC / Identity
    "kyc": ("KYC verification lure", 10),
    "e-kyc": ("KYC verification lure", 10),
    "re-kyc": ("KYC verification lure", 12),
    "pan card": ("PAN credential request", 8),
    "aadhaar": ("Aadhaar credential request", 8),
    "aadhar": ("Aadhaar credential request", 8),
    # Financial / UPI / OTP
    "upi pin": ("UPI PIN harvesting trap", 22),
    "collect request": ("UPI collect request fraud pattern", 18),
    "scan this qr": ("QR code payment trap", 16),
    "enter your upi pin": ("UPI PIN harvesting trap", 24),
    "share the otp": ("Direct OTP solicitation", 24),
    "share otp": ("Direct OTP solicitation", 24),
    "forward the 6-digit": ("OTP interception attempt", 22),
    "read out the otp": ("OTP interception attempt", 22),
    "reply with the otp": ("OTP interception attempt", 22),
    "cvv": ("Card CVV solicitation", 18),
    "netbanking": ("Banking credential reference", 8),
    "processing fee": ("Advance-fee fraud signal", 14),
    "registration fee": ("Advance-fee fraud signal", 14),
    "security deposit": ("Advance-fee fraud signal", 14),
    "tax clearance": ("Advance-fee fraud signal", 14),
    # Rewards / Lottery / Jobs / Investment
    "congratulations": ("Prize / reward lure", 7),
    "lucky winner": ("Lottery lure", 16),
    "lucky draw": ("Lottery lure", 16),
    "kbc": ("KBC lottery impersonation", 18),
    "cashback": ("Cashback bait", 8),
    "gift voucher": ("Gift voucher bait", 10),
    "work from home": ("WFH job lure", 10),
    "part-time": ("Part-time task scam lure", 8),
    "telegram": ("Off-platform Telegram migration", 10),
    "guaranteed return": ("Unrealistic investment return", 18),
    "guaranteed profit": ("Unrealistic investment return", 18),
    "double your money": ("High-yield investment scam", 20),
    "200% return": ("Unrealistic investment return", 20),
    "prepaid task": ("Prepaid task job scam", 18),
    # Remote Access & Phishing
    "anydesk": ("Remote desktop hijack tool (AnyDesk)", 24),
    "teamviewer": ("Remote desktop hijack tool (TeamViewer)", 22),
    "quicksupport": ("Remote desktop hijack tool (QuickSupport)", 22),
    "rustdesk": ("Remote desktop hijack tool (RustDesk)", 22),
    "verify your password": ("Credential phishing request", 18),
    "confirm your password": ("Credential phishing request", 18),
    "update your credit card": ("Payment credential phishing", 16),
    "click here": ("Generic phishing call-to-action", 6),
    "customs": ("Customs parcel scam cue", 10),
    "parcel": ("Courier delivery scam cue", 6),
}

# Category keyword signals to refine multi-class ML category prediction
CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    "KYC Update Scam": ["kyc", "e-kyc", "re-kyc", "pan", "aadhaar", "aadhar", "seeding", "fastag kyc"],
    "UPI Payment Fraud": ["upi", "upi pin", "phonepe", "gpay", "google pay", "paytm", "qr code", "collect request", "bhim", "bharatpe"],
    "Banking Fraud": ["atm card", "debit card", "credit card", "netbanking", "cvv", "loan", "epfo", "income tax refund", "reward points", "bank account"],
    "OTP Theft": ["share otp", "share the otp", "6-digit", "one-time password", "verification code", "read out the otp", "forward the", "sim card"],
    "Fake Job Offers": ["work from home", "part-time", "job", "hiring", "salary", "resume", "shortlisted", "hr recruiter", "liking youtube", "prepaid task", "data entry"],
    "Lottery and Prize Scams": ["lottery", "lucky draw", "lucky winner", "kbc", "iphone", "bumper draw", "sweepstakes", "cash prize", "spin & win", "winner"],
    "Investment Scams": ["crypto", "bitcoin", "usdt", "trading", "stock market", "ipo", "forex", "guaranteed return", "guaranteed profit", "double your money", "roi"],
    "Phishing Attacks": ["microsoft", "google drive", "netflix", "apple id", "icloud", "instagram", "paypal", "mailbox", "password expires", "sign in", "zoom"],
    "Fake Customer Support": ["anydesk", "teamviewer", "quicksupport", "rustdesk", "helpline", "customer care", "electricity", "power connection", "broadband", "gas connection", "trojan"],
    "Delivery and Courier Scams": ["india post", "dhl", "fedex", "bluedart", "dtdc", "delhivery", "parcel", "courier", "customs", "consignment", "redelivery", "shipment"],
}

FREE_EMAIL_PROVIDERS = {
    "gmail.com", "yahoo.com", "yahoo.in", "outlook.com", "hotmail.com",
    "rediffmail.com", "proton.me", "protonmail.com", "yandex.com", "mail.com",
}

IMPERSONATED_ORG_WORDS = [
    "sbi", "hdfc", "icici", "axis", "rbi", "paytm", "phonepe", "amazon",
    "flipkart", "microsoft", "apple", "netflix", "paypal", "incometax",
    "epfo", "indiapost", "uidai", "customs", "fedex", "dhl", "bank", "support", "security",
]

SAFE_OTP_ADVISORY_REGEX = re.compile(
    r"(do\s+not|never|don't|dont)\s+share\s+(this\s+|your\s+)?(otp|pin|cvv|code|password)",
    re.IGNORECASE,
)


def classify_risk_band(risk_score: int, is_url: bool = False) -> Tuple[str, str]:
    """Map composite 0-100 risk score to (risk_level, prediction_label)."""
    if risk_score <= 30:
        return "Low", "Safe"
    if risk_score <= 60:
        return "Medium", "Suspicious"
    return "High", ("Phishing" if is_url else "Scam")


def detect_suspicious_keywords(text: str) -> Tuple[List[str], List[str], int]:
    """Scan text for suspicious phrases, returning matched keywords, reasons, and rule weight."""
    lower = text.lower()
    matched_keywords: List[str] = []
    rule_reasons: List[str] = []
    score = 0

    for kw, (reason, weight) in SUSPICIOUS_KEYWORDS.items():
        if kw in lower:
            matched_keywords.append(kw)
            if reason not in rule_reasons:
                rule_reasons.append(reason)
            score += weight

    return matched_keywords, rule_reasons, min(score, 45)


def determine_scam_category(
    text: str,
    ml_category: str,
    ml_cat_prob: float,
    risk_level: str,
) -> str:
    """Combine rule-based category cues with the trained multi-class ML category classifier."""
    if risk_level == "Low":
        return "Legitimate"

    lower = text.lower()
    rule_scores: Dict[str, int] = {}
    for category, cues in CATEGORY_KEYWORDS.items():
        hits = sum(1 for cue in cues if cue in lower)
        if hits > 0:
            rule_scores[category] = hits

    if rule_scores:
        best_rule_cat, best_hits = max(rule_scores.items(), key=lambda x: x[1])
        # If rules agree strongly or ML probability is moderate, prefer rule-backed category
        if best_hits >= 2 or ml_cat_prob < 0.45:
            return best_rule_cat
        if best_rule_cat == ml_category:
            return ml_category

    if ml_category in SCAM_CATEGORIES:
        return ml_category
    return "Phishing Attacks"


def build_recommendations(risk_level: str, category: str, scan_type: str) -> List[str]:
    """Generate actionable, context-aware cybersecurity recommendations."""
    if risk_level == "Low":
        return [
            "No strong scam or phishing indicators were detected in this content.",
            "Continue exercising standard caution before sharing personal credentials or making payments.",
            "Verify unexpected financial requests directly through official apps or known contacts.",
        ]

    recs: List[str] = []
    if scan_type == "url":
        recs.extend([
            "Do NOT open this link or enter login, banking, or card credentials on the destination site.",
            "Navigate manually to the official website by typing the verified domain into your browser.",
            "Check the exact domain spelling, HTTPS certificate, and avoid shortened links from unknown senders.",
        ])
    elif scan_type == "email":
        recs.extend([
            "Do NOT click links, download attachments, or reply with sensitive information.",
            "Inspect the sender's exact domain carefully and mark the email as phishing in your mail client.",
            "Verify account alerts by logging into the official website or app directly.",
        ])
    else:
        recs.extend([
            "Do NOT click embedded links, scan unknown QR codes, or call phone numbers listed in the message.",
            "Never share OTPs, UPI PINs, ATM PINs, CVV numbers, or netbanking passwords with anyone.",
            "Block the sender and report the incident using ScamShield AI's Report Scam module.",
        ])

    category_specific = {
        "UPI Payment Fraud": "Remember: You NEVER need to enter your UPI PIN or approve a collect request to RECEIVE money.",
        "KYC Update Scam": "Banks and wallet providers never force emergency KYC updates over random SMS links; use the official app or branch.",
        "OTP Theft": "Legitimate bank officers, delivery agents, and customer care will NEVER ask you to read out an OTP.",
        "Fake Customer Support": "Never install remote screen-sharing apps (AnyDesk, TeamViewer, QuickSupport) on instruction from a caller.",
        "Fake Job Offers": "Legitimate employers never ask candidates to pay registration fees, security deposits, or prepaid task amounts.",
        "Investment Scams": "Be wary of guaranteed high returns or WhatsApp/Telegram stock groups; verify advisors on SEBI's official portal.",
        "Delivery and Courier Scams": "Track shipments only via official courier websites/apps and ignore unsolicited customs arrest threats.",
        "Banking Fraud": "If you suspect unauthorized banking activity, call your bank's official toll-free number on the back of your card.",
        "Lottery and Prize Scams": "You cannot win a lottery you never entered, and real prizes never require advance tax or GST payments.",
        "Phishing Attacks": "Enable Two-Factor Authentication (2FA) and change your password immediately if you already interacted with the link.",
    }
    if category in category_specific:
        recs.append(category_specific[category])

    if risk_level == "High":
        recs.append(
            "In India, report financial cyber fraud immediately by calling 1930 or filing a complaint at cybercrime.gov.in."
        )
    return recs


def analyze_message_risk(
    text: str,
    ml_result: Dict[str, Any],
    embedded_url_results: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Centralized risk scoring for SMS / WhatsApp / chat messages."""
    ml_prob = float(ml_result["scam_probability"])
    model_certainty = float(ml_result["model_certainty"])

    matched_keywords, rule_indicators, keyword_score = detect_suspicious_keywords(text)

    # Check embedded URLs evaluated offline by the URL Random Forest
    max_url_risk = 0
    if embedded_url_results:
        for ures in embedded_url_results:
            u_risk = int(ures.get("risk_score", 0))
            if u_risk > max_url_risk:
                max_url_risk = u_risk
        if max_url_risk >= 61:
            rule_indicators.append("Contains high-risk phishing or suspicious URL")
        elif max_url_risk >= 31:
            rule_indicators.append("Contains unverified or suspicious link")

    # Genuine bank OTP warning dampening ("Do NOT share this OTP with anyone")
    has_safe_advisory = bool(SAFE_OTP_ADVISORY_REGEX.search(text))
    has_embedded_risky_url = max_url_risk >= 35
    if has_safe_advisory and not has_embedded_risky_url and keyword_score < 16:
        ml_prob = max(0.03, ml_prob * 0.35)
        rule_indicators.append("Contains legitimate security advisory phrasing ('do not share OTP')")

    # Composite risk score: weighted combination of ML probability (65%) + rules (25%) + embedded URLs (10-25%)
    ml_component = ml_prob * 68.0
    rule_component = min(keyword_score, 32)
    url_component = (max_url_risk * 0.25) if max_url_risk >= 35 else 0.0

    raw_score = ml_component + rule_component + url_component
    # Floor / ceiling guards for strong unanimous signals
    if ml_prob >= 0.85 and keyword_score >= 12:
        raw_score = max(raw_score, 76.0)
    if ml_prob <= 0.15 and keyword_score == 0 and max_url_risk < 30:
        raw_score = min(raw_score, 18.0)

    risk_score = max(0, min(100, int(round(raw_score))))
    risk_level, prediction = classify_risk_band(risk_score, is_url=False)
    category = determine_scam_category(
        text,
        ml_result.get("predicted_category", "Phishing Attacks"),
        float(ml_result.get("category_probability", 0.0)),
        risk_level,
    )

    explanation = _compose_message_explanation(
        prediction, risk_score, ml_prob, category, matched_keywords, rule_indicators, embedded_url_results
    )

    return {
        "prediction": prediction,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "ml_probability": round(ml_prob, 4),
        "confidence_score": round(model_certainty * 100.0, 1),
        "confidence_note": (
            f"Model boundary certainty is {round(model_certainty * 100.0, 1)}% "
            f"(raw ML scam probability: {round(ml_prob * 100.0, 1)}%). "
            "Risk score combines ML probability with rule-based and offline URL indicators."
        ),
        "category": category,
        "suspicious_keywords": matched_keywords,
        "rule_indicators": rule_indicators,
        "explanation": explanation,
        "recommendations": build_recommendations(risk_level, category, "message"),
        "details": {
            "model_name": ml_result.get("model_name"),
            "model_breakdown": ml_result.get("model_breakdown"),
            "embedded_urls_analyzed": embedded_url_results or [],
        },
    }


def analyze_email_risk(
    sender_email: str,
    subject: str,
    body: str,
    ml_result: Dict[str, Any],
    embedded_url_results: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Centralized risk scoring for Email Phishing Detection."""
    combined_text = f"{subject}\n{body}"
    base = analyze_message_risk(combined_text, ml_result, embedded_url_results)

    sender_lower = sender_email.strip().lower()
    sender_domain = sender_lower.split("@")[-1] if "@" in sender_lower else ""
    sender_local = sender_lower.split("@")[0] if "@" in sender_lower else ""

    email_flags: List[str] = []
    sender_penalty = 0

    # 1. Brand impersonation via free webmail provider (e.g., sbi.kyc.support@gmail.com)
    if sender_domain in FREE_EMAIL_PROVIDERS:
        if any(org in sender_local or org in subject.lower() for org in IMPERSONATED_ORG_WORDS):
            email_flags.append(
                f"Official organization/bank referenced from free email provider ({sender_domain})"
            )
            sender_penalty += 18

    # 2. Suspicious sender TLD or excessive hyphens/digits in sender domain
    sender_tld = sender_domain.split(".")[-1] if "." in sender_domain else ""
    if sender_tld in {"xyz", "tk", "top", "click", "icu", "online", "site", "buzz", "work", "cf", "ml"}:
        email_flags.append(f"Sender domain uses high-risk disposable TLD (.{sender_tld})")
        sender_penalty += 20

    if sender_domain.count("-") >= 2 or sum(c.isdigit() for c in sender_domain) >= 4:
        email_flags.append(f"Suspicious sender domain structure ({sender_domain})")
        sender_penalty += 12

    # 3. Urgent / scare-tactic subject line
    subject_lower = subject.lower()
    urgent_subject_cues = [
        "urgent", "action required", "suspended", "blocked", "verify",
        "final notice", "password expire", "unusual sign-in", "kyc", "refund", "winner",
    ]
    matched_subj = [c for c in urgent_subject_cues if c in subject_lower]
    if matched_subj:
        email_flags.append(f"Urgent/phishing subject triggers detected: {', '.join(matched_subj)}")
        sender_penalty += min(12, len(matched_subj) * 5)

    # 4. Credential or sensitive data solicitation in body
    cred_patterns = ["password", "otp", "cvv", "pin", "ssn", "bank details", "credit card", "netbanking"]
    if any(p in body.lower() for p in cred_patterns) and not SAFE_OTP_ADVISORY_REGEX.search(body):
        email_flags.append("Requests sensitive credentials, OTP, or financial details")
        sender_penalty += 10

    new_risk_score = max(0, min(100, base["risk_score"] + sender_penalty))
    risk_level, prediction = classify_risk_band(new_risk_score, is_url=False)
    category = determine_scam_category(
        combined_text,
        ml_result.get("predicted_category", "Phishing Attacks"),
        float(ml_result.get("category_probability", 0.0)),
        risk_level,
    )

    all_indicators = list(dict.fromkeys(email_flags + base["rule_indicators"]))
    explanation = (
        f"Email classified as {prediction} (Risk Score: {new_risk_score}/100, {risk_level} Risk). "
        f"Sender '{sender_email}' and message content evaluated via TF-IDF + Logistic Regression "
        f"(ML probability: {round(base['ml_probability'] * 100, 1)}%) combined with email-specific phishing rules."
    )
    if all_indicators:
        explanation += " Key signals: " + "; ".join(all_indicators[:5]) + "."

    return {
        "prediction": prediction,
        "risk_score": new_risk_score,
        "risk_level": risk_level,
        "ml_probability": base["ml_probability"],
        "confidence_score": base["confidence_score"],
        "confidence_note": base["confidence_note"],
        "category": category,
        "suspicious_keywords": base["suspicious_keywords"],
        "rule_indicators": all_indicators,
        "explanation": explanation,
        "recommendations": build_recommendations(risk_level, category, "email"),
        "details": {
            "sender_email": sender_email,
            "sender_domain": sender_domain,
            "subject": subject,
            "sender_risk_flags": email_flags,
            "model_name": ml_result.get("model_name"),
            "model_breakdown": ml_result.get("model_breakdown"),
            "embedded_urls_analyzed": embedded_url_results or [],
            "safety_note": "Links were analyzed offline and never opened; no attachments were downloaded.",
        },
    }


def analyze_url_risk(raw_url: str, url_ml_result: Dict[str, Any]) -> Dict[str, Any]:
    """Centralized risk scoring for offline Malicious URL Detection."""
    ml_prob = float(url_ml_result["malicious_probability"])
    model_certainty = float(url_ml_result["model_certainty"])
    feats = url_ml_result["numeric_features"]
    meta = url_ml_result["metadata"]

    reasons: List[str] = []
    rule_penalty = 0

    if meta["has_ip_address"]:
        reasons.append("Uses a raw IP address instead of a legitimate domain name")
        rule_penalty += 25
    if not meta["uses_https"]:
        reasons.append("Does not use HTTPS encryption (insecure HTTP protocol)")
        rule_penalty += 10
    if meta["is_shortened_url"]:
        reasons.append("Uses a URL shortening service that conceals the true destination")
        rule_penalty += 18
    if meta["has_suspicious_tld"]:
        reasons.append(f"Uses a high-risk top-level domain (.{meta['tld']})")
        rule_penalty += 16
    if meta["impersonated_brands"]:
        reasons.append(
            f"Possible brand impersonation ({', '.join(meta['impersonated_brands'])}) on unofficial domain '{meta['registered_domain']}'"
        )
        rule_penalty += 24
    if feats["num_at_symbols"] > 0:
        reasons.append("Contains '@' symbol commonly abused to disguise the real host")
        rule_penalty += 20
    if feats["has_double_slash_redirect"] > 0:
        reasons.append("Contains '//' path redirection pattern")
        rule_penalty += 12
    if meta["num_subdomains"] >= 2:
        reasons.append(f"Excessive subdomain nesting ({meta['num_subdomains']} subdomains)")
        rule_penalty += 12
    if feats["url_length"] > 75:
        reasons.append(f"Unusually long URL ({int(feats['url_length'])} characters)")
        rule_penalty += 8
    if feats["num_hyphens"] >= 3:
        reasons.append(f"Multiple hyphens in URL ({int(feats['num_hyphens'])}), typical of lookalike domains")
        rule_penalty += 8
    if meta["matched_keywords"]:
        reasons.append(
            f"Contains sensitive phishing keywords: {', '.join(meta['matched_keywords'][:6])}"
        )
        rule_penalty += min(15, len(meta["matched_keywords"]) * 4)

    # Composite URL risk score: 65% Random Forest probability + 35% offline rule signals
    raw_score = (ml_prob * 65.0) + min(rule_penalty, 35)
    if ml_prob >= 0.85 and rule_penalty >= 15:
        raw_score = max(raw_score, 78.0)
    if ml_prob <= 0.15 and rule_penalty == 0:
        raw_score = min(raw_score, 12.0)

    risk_score = max(0, min(100, int(round(raw_score))))
    risk_level, prediction = classify_risk_band(risk_score, is_url=True)

    category = "Legitimate"
    if risk_level != "Low":
        lower_url = raw_url.lower()
        if any(k in lower_url for k in ["kyc", "pan", "aadhaar"]):
            category = "KYC Update Scam"
        elif any(k in lower_url for k in ["upi", "paytm", "phonepe", "gpay", "cashback"]):
            category = "UPI Payment Fraud"
        elif any(k in lower_url for k in ["sbi", "hdfc", "icici", "axis", "bank", "netbanking"]):
            category = "Banking Fraud"
        elif any(k in lower_url for k in ["parcel", "indiapost", "dhl", "fedex", "customs", "delivery"]):
            category = "Delivery and Courier Scams"
        elif any(k in lower_url for k in ["job", "wfh", "hire"]):
            category = "Fake Job Offers"
        elif any(k in lower_url for k in ["lottery", "prize", "reward", "claim"]):
            category = "Lottery and Prize Scams"
        else:
            category = "Phishing Attacks"

    if not reasons:
        reasons.append("Standard domain structure with HTTPS and no lexical phishing anomalies detected.")

    explanation = (
        f"Offline lexical analysis and Random Forest classification rated this URL as {prediction} "
        f"(Risk Score: {risk_score}/100, {risk_level} Risk; ML malicious probability: {round(ml_prob * 100, 1)}%). "
        + " ".join(r + "." for r in reasons[:4])
    )

    return {
        "prediction": prediction,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "ml_probability": round(ml_prob, 4),
        "confidence_score": round(model_certainty * 100.0, 1),
        "confidence_note": (
            f"Random Forest boundary certainty is {round(model_certainty * 100.0, 1)}% "
            f"(raw ML malicious probability: {round(ml_prob * 100.0, 1)}%). "
            "Evaluated purely offline without visiting the target URL."
        ),
        "category": category,
        "suspicious_keywords": meta["matched_keywords"],
        "rule_indicators": reasons,
        "explanation": explanation,
        "recommendations": build_recommendations(risk_level, category, "url"),
        "details": {
            "model_name": url_ml_result.get("model_name"),
            "url_characteristics": {
                "normalized_url": meta["normalized_url"],
                "hostname": meta["hostname"],
                "registered_domain": meta["registered_domain"],
                "tld": meta["tld"],
                "uses_https": meta["uses_https"],
                "url_length": meta["url_length"],
                "num_dots": meta["num_dots"],
                "num_special_chars": meta["num_special_chars"],
                "num_subdomains": meta["num_subdomains"],
                "has_ip_address": meta["has_ip_address"],
                "is_shortened_url": meta["is_shortened_url"],
                "has_suspicious_tld": meta["has_suspicious_tld"],
                "impersonated_brands": meta["impersonated_brands"],
                "url_entropy": meta["url_entropy"],
            },
            "numeric_features": feats,
            "safety_note": "Analyzed 100% offline. ScamShield AI never visits or fetches suspicious URLs.",
        },
    }


def _compose_message_explanation(
    prediction: str,
    risk_score: int,
    ml_prob: float,
    category: str,
    keywords: List[str],
    indicators: List[str],
    embedded_urls: Optional[List[Dict[str, Any]]],
) -> str:
    parts = [
        f"Classified as {prediction} (Risk Score: {risk_score}/100) using TF-IDF + Logistic Regression "
        f"(ML scam probability: {round(ml_prob * 100.0, 1)}%)."
    ]
    if category != "Legitimate":
        parts.append(f"Primary threat category: {category}.")
    if indicators:
        parts.append("Detected threat signals: " + "; ".join(indicators[:4]) + ".")
    elif keywords:
        parts.append("Flagged terms: " + ", ".join(keywords[:6]) + ".")
    else:
        parts.append("Language structure matches typical benign communication with no social-engineering red flags.")
    if embedded_urls:
        parts.append(f"Offline URL engine also inspected {len(embedded_urls)} embedded link(s).")
    return " ".join(parts)
