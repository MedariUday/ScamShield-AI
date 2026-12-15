"""Domain constants for ScamShield AI collections, scam categories, and risk bands."""

SCAM_CATEGORIES = [
    "Banking Fraud",
    "UPI Payment Fraud",
    "KYC Update Scam",
    "Fake Job Offers",
    "Lottery and Prize Scams",
    "Investment Scams",
    "Phishing Attacks",
    "OTP Theft",
    "Fake Customer Support",
    "Delivery and Courier Scams",
]

VALID_SCAN_TYPES = {"message", "email", "url"}
VALID_RISK_LEVELS = {"Low", "Medium", "High"}
VALID_REPORT_STATUSES = {"Pending", "Under Review", "Verified Scam", "Rejected"}
VALID_ROLES = {"user", "admin"}
