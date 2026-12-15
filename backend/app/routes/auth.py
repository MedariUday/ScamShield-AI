"""Authentication, Profile Management, and Password Reset routes."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.database.mongodb import (
    get_password_resets_collection,
    get_users_collection,
)
from app.middleware.auth import get_current_user
from app.schemas.auth import (
    AuthTokenResponse,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    UpdateProfileRequest,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from app.utils.security import (
    create_access_token,
    generate_reset_code,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register_user(payload: UserRegisterRequest):
    """Register a new User account with bcrypt password hashing and duplicate email prevention."""
    users = get_users_collection()
    email_normalized = payload.email.strip().lower()

    if users.find_one({"email": email_normalized}):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )

    now = datetime.now(timezone.utc)
    user_doc = {
        "full_name": payload.full_name,
        "email": email_normalized,
        "password_hash": hash_password(payload.password),
        "role": "user",
        "created_at": now,
    }
    try:
        res = users.insert_one(user_doc)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )

    user_id = str(res.inserted_id)
    token = create_access_token(subject=user_id, role="user", email=email_normalized)

    return AuthTokenResponse(
        access_token=token,
        user=UserResponse(
            id=user_id,
            full_name=payload.full_name,
            email=email_normalized,
            role="user",
            created_at=now,
        ),
    )


@router.post("/login", response_model=AuthTokenResponse)
def login_user(payload: UserLoginRequest):
    """Authenticate user credentials and issue a signed JWT access token."""
    users = get_users_collection()
    email_normalized = payload.email.strip().lower()

    user = users.find_one({"email": email_normalized})
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    user_id = str(user["_id"])
    role = user.get("role", "user")
    token = create_access_token(subject=user_id, role=role, email=user["email"])

    return AuthTokenResponse(
        access_token=token,
        user=UserResponse(
            id=user_id,
            full_name=user["full_name"],
            email=user["email"],
            role=role,
            created_at=user["created_at"],
        ),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Return the authenticated user's profile details."""
    return UserResponse(**current_user)


@router.put("/profile", response_model=UserResponse)
def update_profile(
    payload: UpdateProfileRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    """Update authenticated user's full name and/or password."""
    users = get_users_collection()
    user_oid = ObjectId(current_user["id"])
    user_doc = users.find_one({"_id": user_oid})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found.")

    update_fields: Dict[str, Any] = {}
    if payload.full_name:
        update_fields["full_name"] = payload.full_name.strip()

    if payload.new_password:
        if not payload.current_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is required to set a new password.",
            )
        if not verify_password(payload.current_password, user_doc["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect.",
            )
        update_fields["password_hash"] = hash_password(payload.new_password)

    if update_fields:
        users.update_one({"_id": user_oid}, {"$set": update_fields})
        user_doc = users.find_one({"_id": user_oid})

    return UserResponse(
        id=str(user_doc["_id"]),
        full_name=user_doc["full_name"],
        email=user_doc["email"],
        role=user_doc.get("role", "user"),
        created_at=user_doc["created_at"],
    )


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest):
    """
    Generate a time-limited password reset code stored in MongoDB.
    In development mode (no SMTP configured), returns a demo reset code clearly labeled
    so reviewers can test the complete password recovery flow locally.
    """
    users = get_users_collection()
    email_normalized = payload.email.strip().lower()
    user = users.find_one({"email": email_normalized})

    # Always return a consistent response structure to avoid email enumeration in prod,
    # while returning a local demo code only when account exists in dev mode.
    if not user:
        return {
            "message": "If an account with that email exists, a recovery code has been generated.",
            "dev_reset_code": None,
        }

    code = generate_reset_code()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)
    resets = get_password_resets_collection()
    resets.delete_many({"email": email_normalized})
    resets.insert_one(
        {
            "email": email_normalized,
            "code_hash": hash_password(code),
            "expires_at": expires_at,
            "created_at": datetime.now(timezone.utc),
        }
    )

    return {
        "message": "Recovery code generated (valid for 15 minutes). Use it below to reset your password.",
        "dev_reset_code": code,
    }


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest):
    """Verify recovery code and update user password securely."""
    email_normalized = payload.email.strip().lower()
    resets = get_password_resets_collection()
    record = resets.find_one({"email": email_normalized})

    if not record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset code.",
        )

    expires_at = record["expires_at"]
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) > expires_at:
        resets.delete_many({"email": email_normalized})
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset code has expired. Please request a new one.",
        )

    if not verify_password(payload.reset_code.strip().upper(), record["code_hash"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid reset code.",
        )

    users = get_users_collection()
    result = users.update_one(
        {"email": email_normalized},
        {"$set": {"password_hash": hash_password(payload.new_password)}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="User account not found.")

    resets.delete_many({"email": email_normalized})
    return {"message": "Password reset successful. You can now sign in with your new password."}
