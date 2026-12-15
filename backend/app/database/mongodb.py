"""
MongoDB database connection, collection accessors, index creation, and admin seeding.

Collections managed:
  - Users
  - ScanHistory
  - ScamReports
  - Feedback
  - PasswordResets (for functional Forgot Password workflow)
"""

import logging
from datetime import datetime, timezone
from typing import Optional

from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.collection import Collection
from pymongo.database import Database

from app.config.settings import settings
from app.utils.security import hash_password

logger = logging.getLogger("scamshield.database")

_client: Optional[MongoClient] = None
_db: Optional[Database] = None


def connect_to_mongo() -> Database:
    """Initialize MongoClient, verify connectivity, and create collection indexes."""
    global _client, _db
    if _db is not None:
        return _db

    _client = MongoClient(
        settings.MONGODB_URI,
        serverSelectionTimeoutMS=5000,
        connectTimeoutMS=5000,
    )
    # Verify connection early
    _client.admin.command("ping")
    _db = _client[settings.MONGODB_DB_NAME]
    _ensure_indexes(_db)
    _seed_default_admin(_db)
    logger.info("Connected to MongoDB database '%s'", settings.MONGODB_DB_NAME)
    return _db


def close_mongo_connection() -> None:
    """Close MongoDB client cleanly on application shutdown."""
    global _client, _db
    if _client is not None:
        _client.close()
        _client = None
        _db = None
        logger.info("MongoDB connection closed")


def get_database() -> Database:
    """Return active MongoDB Database instance, connecting lazily if needed."""
    if _db is None:
        return connect_to_mongo()
    return _db


def get_users_collection() -> Collection:
    return get_database()["Users"]


def get_scan_history_collection() -> Collection:
    return get_database()["ScanHistory"]


def get_scam_reports_collection() -> Collection:
    return get_database()["ScamReports"]


def get_feedback_collection() -> Collection:
    return get_database()["Feedback"]


def get_password_resets_collection() -> Collection:
    return get_database()["PasswordResets"]


def _ensure_indexes(db: Database) -> None:
    """Create indexes for fast queries, unique email enforcement, and TTL cleanup."""
    db["Users"].create_index([("email", ASCENDING)], unique=True, name="idx_users_email_unique")
    db["Users"].create_index([("role", ASCENDING)], name="idx_users_role")

    db["ScanHistory"].create_index(
        [("user_id", ASCENDING), ("created_at", DESCENDING)],
        name="idx_scans_user_date",
    )
    db["ScanHistory"].create_index([("scan_type", ASCENDING)], name="idx_scans_type")
    db["ScanHistory"].create_index([("risk_level", ASCENDING)], name="idx_scans_risk_level")
    db["ScanHistory"].create_index([("category", ASCENDING)], name="idx_scans_category")

    db["ScamReports"].create_index(
        [("status", ASCENDING), ("created_at", DESCENDING)],
        name="idx_reports_status_date",
    )
    db["ScamReports"].create_index([("user_id", ASCENDING)], name="idx_reports_user")

    db["Feedback"].create_index([("scan_id", ASCENDING)], name="idx_feedback_scan")
    db["Feedback"].create_index([("user_id", ASCENDING)], name="idx_feedback_user")

    db["PasswordResets"].create_index([("email", ASCENDING)], name="idx_resets_email")
    db["PasswordResets"].create_index(
        [("expires_at", ASCENDING)], expireAfterSeconds=0, name="idx_resets_ttl"
    )


def _seed_default_admin(db: Database) -> None:
    """Seed an initial Admin account if enabled and not already present."""
    if not settings.SEED_DEFAULT_ADMIN:
        return
    email = settings.DEFAULT_ADMIN_EMAIL.strip().lower()
    existing = db["Users"].find_one({"email": email})
    if existing:
        return

    db["Users"].insert_one(
        {
            "full_name": settings.DEFAULT_ADMIN_NAME,
            "email": email,
            "password_hash": hash_password(settings.DEFAULT_ADMIN_PASSWORD),
            "role": "admin",
            "created_at": datetime.now(timezone.utc),
        }
    )
    logger.info("Seeded default admin account: %s", email)
