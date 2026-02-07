"""
FastAPI dependencies for authentication and authorization.

This module provides:
- get_current_user: Dependency to extract and verify authenticated user from JWT token
- Automatic user creation on first authentication
- User activity tracking (last_seen updates)

Usage in FastAPI routes:
    @app.get("/protected")
    async def protected_route(user: AuthUser = Depends(get_current_user)):
        return {"message": f"Hello {user.email}"}

The dependency automatically:
- Extracts JWT token from Authorization: Bearer <token> header
- Verifies token signature and expiration
- Creates user record in database on first authentication
- Updates last_seen timestamp on subsequent authentications
- Returns AuthUser object with user_id and email
- Raises 401 Unauthorized if token is missing or invalid
"""

from datetime import datetime
from typing import Optional

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select

from backend.src.auth.jwt_handler import verify_jwt_token, AuthenticationError
from backend.src.schemas.auth import AuthUser
from backend.src.models.user import User
from backend.src.database.connection import get_session


# HTTPBearer security scheme for extracting JWT tokens from Authorization header
# auto_error=False allows us to handle missing Authorization header explicitly
# with a custom error message instead of the default 403 response
security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    session: Session = Depends(get_session)
) -> AuthUser:
    """
    FastAPI dependency to extract and verify the current authenticated user.

    This dependency:
    1. Checks if Authorization: Bearer <token> header is present
    2. Extracts JWT token from the header
    3. Verifies token signature using BETTER_AUTH_SECRET
    4. Validates token expiration and required claims
    5. Creates user record in database if first authentication
    6. Updates last_seen timestamp for existing users
    7. Returns AuthUser object with user_id and email

    Args:
        credentials: HTTP authorization credentials (automatically injected by FastAPI)
                    Will be None if Authorization header is missing
        session: Database session (automatically injected by FastAPI)

    Returns:
        AuthUser: Immutable object containing authenticated user's ID and email

    Raises:
        AuthenticationError (401): If token is missing, invalid, or expired

    Usage:
        @app.get("/api/tasks")
        async def get_tasks(user: AuthUser = Depends(get_current_user)):
            # user.user_id and user.email are now available
            return {"user_id": user.user_id, "email": user.email}

    User Lifecycle:
        - First authentication: Creates user record in database
        - Subsequent authentications: Updates last_seen timestamp
        - User deletion: Handled via separate endpoint (Better Auth webhook)

    Security:
        - Token is never logged
        - Generic error messages prevent information leakage
        - Signature verification uses constant-time comparison
        - Expiration is automatically validated

    Example Request:
        GET /api/tasks
        Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

    Example Response (Success):
        {"user_id": "user123", "email": "user@example.com"}

    Example Response (Failure - Missing Token):
        401 Unauthorized
        {"detail": "Authentication required"}

    Example Response (Failure - Invalid Token):
        401 Unauthorized
        {"detail": "Invalid token"}
    """
    # T025: Check if Authorization header is present
    # If credentials is None, the Authorization header was not provided
    if credentials is None:
        raise AuthenticationError(detail="Authentication required")

    # Extract token from credentials
    # credentials.credentials contains the token without "Bearer " prefix
    token = credentials.credentials

    # Verify token and extract user information
    # This will raise AuthenticationError (401) if token is invalid
    auth_user = verify_jwt_token(token)

    # Ensure user exists in database (create if first time)
    # This provides referential integrity for foreign key constraints
    user = session.exec(
        select(User).where(User.id == auth_user.user_id)
    ).first()

    if not user:
        # First authentication - create user record
        user = User(
            id=auth_user.user_id,
            email=auth_user.email,
            created_at=datetime.utcnow(),
            last_seen=datetime.utcnow(),
            is_active=True
        )
        session.add(user)
        session.commit()
    else:
        # Existing user - update last_seen timestamp
        user.last_seen = datetime.utcnow()
        session.add(user)
        session.commit()

    return auth_user

