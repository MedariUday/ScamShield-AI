"""
Text preprocessing pipeline for ScamShield AI NLP models.

Performs normalization, token tagging for URLs/emails/currency/phone patterns,
punctuation removal, NLTK stopword filtering (with built-in fallback), and
Porter stemming so TF-IDF features generalize well across scam phrasing.
"""

import re
import string
from typing import List, Set

import nltk
from nltk.stem import PorterStemmer

# Curated fallback English stopwords in case NLTK data download is offline
FALLBACK_STOPWORDS: Set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but", "by",
    "for", "from", "had", "has", "have", "he", "her", "here", "hers", "him",
    "his", "how", "i", "if", "in", "into", "is", "it", "its", "just", "me",
    "my", "of", "on", "or", "our", "ours", "she", "so", "some", "such", "than",
    "that", "the", "their", "theirs", "them", "then", "there", "these", "they",
    "this", "those", "to", "too", "us", "was", "we", "were", "what", "when",
    "where", "which", "who", "whom", "why", "with", "you", "your", "yours",
}

_STOPWORDS_CACHE: Set[str] | None = None
_STEMMER = PorterStemmer()


def _load_stopwords() -> Set[str]:
    """Load NLTK English stopwords while preserving negation words critical for scam vs safe detection."""
    global _STOPWORDS_CACHE
    if _STOPWORDS_CACHE is not None:
        return _STOPWORDS_CACHE

    words = set(FALLBACK_STOPWORDS)
    try:
        from nltk.corpus import stopwords

        try:
            words = set(stopwords.words("english"))
        except LookupError:
            nltk.download("stopwords", quiet=True)
            words = set(stopwords.words("english"))
    except Exception:
        words = set(FALLBACK_STOPWORDS)

    # Keep negation & urgency cues ("not", "never", "no", "don't", "do") because
    # "do not share OTP" vs "share OTP now" completely flips scam intent.
    keep_words = {"no", "not", "nor", "never", "don", "dont", "do", "now", "only", "up", "off"}
    _STOPWORDS_CACHE = words - keep_words
    return _STOPWORDS_CACHE


# Precompiled regex patterns for signal-preserving normalization
URL_PATTERN = re.compile(r"(https?://\S+|www\.\S+|[a-zA-Z0-9-]+\.(com|in|net|org|xyz|tk|top|click|info|co|link|ly|bit)/\S*)", re.IGNORECASE)
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
UPI_PATTERN = re.compile(r"\b[a-zA-Z0-9._-]{2,}@(okaxis|okhdfcbank|okicici|oksbi|ybl|ibl|axl|paytm|upi|apl)\b", re.IGNORECASE)
PHONE_PATTERN = re.compile(r"(?:\+?91[\s-]?)?[6-9]\d{9}\b|\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b")
CURRENCY_PATTERN = re.compile(r"(?:rs\.?|inr|₹|\$|usd|eur)\s*\d[\d,]*(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?\s*(?:rs|inr|lakh|lakhs|crore|rupees|dollars)\b", re.IGNORECASE)
OTP_CODE_PATTERN = re.compile(r"\b\d{4,6}\b")
NON_ALPHA_PATTERN = re.compile(r"[^a-z0-9_\s]")
WHITESPACE_PATTERN = re.compile(r"\s+")


def preprocess_text(text: str, use_stemming: bool = True) -> str:
    """
    Clean and normalize a message or email body for TF-IDF vectorization.

    Replaces URLs, UPI IDs, emails, phone numbers, and currency amounts with
    explicit semantic tokens so ML models learn structural scam indicators.
    """
    if not text or not isinstance(text, str):
        return ""

    cleaned = text.lower().strip()

    # Preserve high-signal structural entities as semantic tokens
    cleaned = UPI_PATTERN.sub(" token_upi_id ", cleaned)
    cleaned = EMAIL_PATTERN.sub(" token_email_addr ", cleaned)
    cleaned = URL_PATTERN.sub(" token_url_link ", cleaned)
    cleaned = CURRENCY_PATTERN.sub(" token_money_amount ", cleaned)
    cleaned = PHONE_PATTERN.sub(" token_phone_num ", cleaned)
    cleaned = OTP_CODE_PATTERN.sub(" token_num_code ", cleaned)

    # Remove punctuation and non-alphanumeric characters (preserving underscores in semantic tokens)
    cleaned = NON_ALPHA_PATTERN.sub(" ", cleaned)
    cleaned = WHITESPACE_PATTERN.sub(" ", cleaned).strip()

    stopwords_set = _load_stopwords()
    tokens: List[str] = []
    for token in cleaned.split():
        if len(token) <= 1:
            continue
        if token in stopwords_set:
            continue
        if token.startswith("token_"):
            tokens.append(token)
        elif use_stemming:
            tokens.append(_STEMMER.stem(token))
        else:
            tokens.append(token)

    return " ".join(tokens)


def extract_urls_from_text(text: str) -> List[str]:
    """Extract raw URL-like strings from text without ever visiting them."""
    if not text:
        return []
    matches = re.findall(r"(?:https?://|www\.)[^\s<>\"'()]+", text, flags=re.IGNORECASE)
    return [m.rstrip(".,;:!?") for m in matches]
