"""
Offline URL lexical & structural feature extraction for ScamShield AI.

SECURITY GUARANTEE:
This module NEVER initiates network requests, DNS lookups, or HTTP fetches
to the scanned URL. All analysis is performed purely offline on the URL string.
"""

import math
import re
from collections import Counter
from typing import Dict, List, Tuple
from urllib.parse import urlparse

# Known URL shortening domains frequently abused to mask phishing destinations
SHORTENING_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly",
    "adf.ly", "bit.do", "mcaf.ee", "su.pr", "tiny.cc", "rb.gy", "cutt.ly",
    "shorturl.at", "rebrand.ly", "bl.ink", "v.gd", "s.id", "clck.ru",
}

# Top-level domains disproportionately seen in disposable phishing campaigns
SUSPICIOUS_TLDS = {
    "tk", "ml", "ga", "cf", "gq", "xyz", "top", "click", "link", "work",
    "buzz", "club", "icu", "vip", "loan", "win", "bid", "stream", "zip",
    "mov", "support", "online", "site", "website", "space", "live", "info",
}

# High-risk phishing / credential harvesting keywords in URLs
SUSPICIOUS_URL_KEYWORDS = [
    "login", "signin", "sign-in", "verify", "verification", "update", "secure",
    "account", "banking", "bank", "kyc", "pan", "aadhaar", "aadhar", "upi",
    "paytm", "phonepe", "gpay", "sbi", "hdfc", "icici", "axis", "otp",
    "password", "confirm", "wallet", "reward", "prize", "lottery", "claim",
    "refund", "support", "helpdesk", "suspend", "blocked", "unlock", "free",
    "bonus", "cashback", "delivery", "customs", "parcel", "fedex", "dhl",
    "indiapost", "epfo", "income-tax", "incometax", "netbanking", "webscr",
    "paypal", "amazon", "flipkart", "microsoft", "apple", "netflix",
]

# Trusted brand names often impersonated in subdomains or hyphenated lookalikes
IMPERSONATED_BRANDS = [
    "sbi", "onlinesbi", "hdfcbank", "hdfc", "icicibank", "icici", "axisbank",
    "paytm", "phonepe", "googlepay", "gpay", "npci", "uidai", "incometax",
    "indiapost", "amazon", "flipkart", "paypal", "microsoft", "google",
    "apple", "netflix", "whatsapp", "instagram", "facebook", "dhl", "fedex",
]

# Legitimate official domains for brand impersonation check
OFFICIAL_BRAND_DOMAINS = {
    "sbi": {"sbi.co.in", "onlinesbi.sbi", "onlinesbi.com"},
    "onlinesbi": {"onlinesbi.sbi", "onlinesbi.com", "sbi.co.in"},
    "hdfcbank": {"hdfcbank.com"},
    "hdfc": {"hdfcbank.com", "hdfc.com"},
    "icicibank": {"icicibank.com"},
    "icici": {"icicibank.com"},
    "axisbank": {"axisbank.com"},
    "paytm": {"paytm.com"},
    "phonepe": {"phonepe.com"},
    "googlepay": {"pay.google.com", "google.com"},
    "gpay": {"pay.google.com", "google.com"},
    "npci": {"npci.org.in"},
    "uidai": {"uidai.gov.in"},
    "incometax": {"incometax.gov.in", "incometaxindia.gov.in"},
    "indiapost": {"indiapost.gov.in"},
    "amazon": {"amazon.com", "amazon.in"},
    "flipkart": {"flipkart.com"},
    "paypal": {"paypal.com"},
    "microsoft": {"microsoft.com", "live.com", "office.com"},
    "google": {"google.com", "google.co.in"},
    "apple": {"apple.com", "icloud.com"},
    "netflix": {"netflix.com"},
    "whatsapp": {"whatsapp.com"},
    "instagram": {"instagram.com"},
    "facebook": {"facebook.com"},
    "dhl": {"dhl.com"},
    "fedex": {"fedex.com"},
}

IP_ADDRESS_REGEX = re.compile(
    r"^(?:(?:\d{1,3}\.){3}\d{1,3}|0x[0-9a-fA-F]+|\[?[0-9a-fA-F:]+\]?)$"
)

# Exact ordered list of numerical feature columns used by ML models
URL_FEATURE_NAMES: List[str] = [
    "url_length",
    "hostname_length",
    "path_length",
    "query_length",
    "num_dots",
    "num_hyphens",
    "num_underscores",
    "num_slashes",
    "num_question_marks",
    "num_equals",
    "num_at_symbols",
    "num_special_chars",
    "num_digits",
    "digit_ratio",
    "has_ip_address",
    "uses_https",
    "has_double_slash_redirect",
    "num_subdomains",
    "is_shortened_url",
    "suspicious_keyword_count",
    "has_suspicious_tld",
    "brand_impersonation_flag",
    "url_entropy",
    "has_non_standard_port",
]


def _shannon_entropy(value: str) -> float:
    """Calculate Shannon entropy of a string to detect randomly generated phishing domains/paths."""
    if not value:
        return 0.0
    counts = Counter(value)
    length = len(value)
    return round(-sum((c / length) * math.log2(c / length) for c in counts.values()), 4)


def normalize_url(raw_url: str) -> str:
    """Ensure URL has a scheme so urlparse parses hostname/path consistently."""
    url = raw_url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url
    return url


def _get_registered_domain(hostname: str) -> str:
    """Extract approximate registrable domain (handles common two-part TLDs like .co.in, .gov.in)."""
    host = hostname.lower().strip(".")
    if host.startswith("www."):
        host = host[4:]
    parts = host.split(".")
    if len(parts) <= 2:
        return host
    two_part_tlds = {"co.in", "gov.in", "org.in", "ac.in", "nic.in", "co.uk", "org.uk", "com.au"}
    last_two = ".".join(parts[-2:])
    if last_two in two_part_tlds and len(parts) >= 3:
        return ".".join(parts[-3:])
    return last_two


def extract_url_features(raw_url: str) -> Tuple[Dict[str, float], Dict[str, object]]:
    """
    Extract numerical ML features AND human-readable metadata from a URL offline.

    Returns:
        (numeric_features_dict, metadata_dict)
    """
    original = raw_url.strip()
    normalized = normalize_url(original)
    parsed = urlparse(normalized)

    scheme = (parsed.scheme or "").lower()
    netloc = parsed.netloc or ""
    hostname = (parsed.hostname or "").lower()
    path = parsed.path or ""
    query = parsed.query or ""

    # Determine TLD and subdomains
    host_parts = [p for p in hostname.split(".") if p]
    tld = host_parts[-1] if len(host_parts) >= 2 else ""
    reg_domain = _get_registered_domain(hostname) if hostname else ""

    # Check IP address presence
    has_ip = 1 if (hostname and IP_ADDRESS_REGEX.match(hostname)) else 0

    # Subdomain count (excluding www and registrable domain parts)
    if has_ip or not hostname:
        num_subdomains = 0
    else:
        clean_host = hostname[4:] if hostname.startswith("www.") else hostname
        reg_parts_count = len(reg_domain.split(".")) if reg_domain else 2
        total_parts = len([p for p in clean_host.split(".") if p])
        num_subdomains = max(0, total_parts - reg_parts_count)

    # Shortener detection
    is_shortened = 1 if (hostname in SHORTENING_DOMAINS or reg_domain in SHORTENING_DOMAINS) else 0

    # Keyword detection
    lower_url = original.lower()
    matched_keywords = sorted({kw for kw in SUSPICIOUS_URL_KEYWORDS if kw in lower_url})

    # Brand impersonation check (brand appears in URL/subdomain/path, but domain is NOT official)
    impersonated_brands = []
    for brand in IMPERSONATED_BRANDS:
        if brand in lower_url:
            official_set = OFFICIAL_BRAND_DOMAINS.get(brand, set())
            if reg_domain not in official_set:
                impersonated_brands.append(brand)

    # Special character counts
    special_chars = re.findall(r"[@!#$%^&*()+=\[\]{};:'\"<>?,~|`\\-]", original)
    num_digits = sum(ch.isdigit() for ch in original)
    url_len = len(original)

    # Check for double-slash redirect after protocol (e.g., http://a.com//http://evil.com)
    protocol_end = normalized.find("://") + 3
    has_double_slash_redirect = 1 if "//" in normalized[protocol_end:] else 0

    # Non-standard port check
    has_non_standard_port = 0
    try:
        if parsed.port is not None and parsed.port not in (80, 443):
            has_non_standard_port = 1
    except ValueError:
        has_non_standard_port = 1

    numeric_features: Dict[str, float] = {
        "url_length": float(url_len),
        "hostname_length": float(len(hostname)),
        "path_length": float(len(path)),
        "query_length": float(len(query)),
        "num_dots": float(original.count(".")),
        "num_hyphens": float(original.count("-")),
        "num_underscores": float(original.count("_")),
        "num_slashes": float(original.count("/")),
        "num_question_marks": float(original.count("?")),
        "num_equals": float(original.count("=")),
        "num_at_symbols": float(original.count("@")),
        "num_special_chars": float(len(special_chars)),
        "num_digits": float(num_digits),
        "digit_ratio": round(num_digits / url_len, 4) if url_len > 0 else 0.0,
        "has_ip_address": float(has_ip),
        "uses_https": 1.0 if scheme == "https" else 0.0,
        "has_double_slash_redirect": float(has_double_slash_redirect),
        "num_subdomains": float(num_subdomains),
        "is_shortened_url": float(is_shortened),
        "suspicious_keyword_count": float(len(matched_keywords)),
        "has_suspicious_tld": 1.0 if tld in SUSPICIOUS_TLDS else 0.0,
        "brand_impersonation_flag": 1.0 if len(impersonated_brands) > 0 else 0.0,
        "url_entropy": _shannon_entropy(hostname + path),
        "has_non_standard_port": float(has_non_standard_port),
    }

    metadata: Dict[str, object] = {
        "normalized_url": normalized,
        "scheme": scheme,
        "hostname": hostname,
        "registered_domain": reg_domain,
        "tld": tld,
        "path": path,
        "matched_keywords": matched_keywords,
        "impersonated_brands": sorted(set(impersonated_brands)),
        "uses_https": scheme == "https",
        "has_ip_address": bool(has_ip),
        "is_shortened_url": bool(is_shortened),
        "has_suspicious_tld": tld in SUSPICIOUS_TLDS,
        "num_subdomains": num_subdomains,
        "url_length": url_len,
        "num_dots": original.count("."),
        "num_special_chars": len(special_chars),
        "url_entropy": numeric_features["url_entropy"],
    }

    return numeric_features, metadata


def features_to_vector(numeric_features: Dict[str, float]) -> List[float]:
    """Convert feature dictionary into an ordered vector matching URL_FEATURE_NAMES."""
    return [float(numeric_features[name]) for name in URL_FEATURE_NAMES]
