"""Security utilities: bcrypt password hashing, JWT tokens, and sensitive data masking."""

import re
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import bcrypt
import jwt

from app.config.settings import settings


def hash_password(plain_password: str) -> str:
    """Hash a plain-text password using bcrypt with automatic salt generation."""
    password_bytes = plain_password.encode("utf-8")
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plain-text password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )
    except Exception:
        return False


def create_access_token(
    subject: str,
    role: str,
    email: str,
    expires_minutes: Optional[int] = None,
) -> str:
    """Create a signed HS256 JWT access token."""
    expire_delta = timedelta(
        minutes=expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    now = datetime.now(timezone.utc)
    payload: Dict[str, Any] = {
        "sub": subject,
        "role": role,
        "email": email,
        "iat": now,
        "exp": now + expire_delta,
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode and validate a JWT access token."""
    return jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )


def generate_reset_code() -> str:
    """Generate a cryptographically secure 8-character uppercase reset token."""
    return secrets.token_hex(4).upper()


def mask_sensitive_preview(content: str, max_len: int = 120) -> str:
    """
    Create a safe preview snippet for scan history tables by masking long digit
    sequences (potential card/account/OTP numbers) and truncating cleanly.
    """
    if not content:
        return ""
    masked = re.sub(r"\b(\d{4})\d{4,8}(\d{2,4})\b", r"\1****\2", content)
    masked = re.sub(r"\s+", " ", masked).strip()
    if len(masked) > max_len:
        return masked[: max_len - 3] + "..."
    return masked
