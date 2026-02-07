"""
JWT token verification and authentication error handling.

This module provides:
- AuthenticationError: Custom exception for authentication failures
- verify_jwt_token: Function to decode and verify JWT tokens

Security Notes:
- NEVER log JWT tokens or the BETTER_AUTH_SECRET
- Use constant-time comparison for signature verification (handled by PyJWT)
- Return generic error messages that don't leak sensitive information
"""

import logging
import os
from datetime import datetime
from typing import Optional

import jwt
from fastapi import HTTPException, status

from ..schemas.auth import AuthUser, TokenPayload


# Configure logger for authentication events
# T029: Logging for authentication failures
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class AuthenticationError(HTTPException):
    """
    Custom exception for authentication failures.

    Automatically sets:
    - Status code: 401 Unauthorized
    - WWW-Authenticate: Bearer header (required by OAuth2 spec)

    Args:
        detail: Human-readable error message describing the authentication failure

    Example:
        raise AuthenticationError(detail="Invalid token signature")
    """

    def __init__(self, detail: str = "Could not validate credentials"):
        """
        Initialize authentication error with 401 status and Bearer scheme.

        Args:
            detail: Error message to return to client (default: generic message)
        """
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )


class AuthorizationError(HTTPException):
    """
    Custom exception for authorization failures.

    Automatically sets:
    - Status code: 403 Forbidden

    Used when authentication succeeds but the user lacks permission to access
    the requested resource (e.g., trying to access another user's data).

    Args:
        detail: Human-readable error message describing the authorization failure

    Example:
        raise AuthorizationError(detail="Access denied")
    """

    def __init__(self, detail: str = "Access denied"):
        """
        Initialize authorization error with 403 status.

        Args:
            detail: Error message to return to client (default: "Access denied")
        """
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
        )


# Load BETTER_AUTH_SECRET from environment at module initialization
# This ensures the secret is available before any requests are processed
BETTER_AUTH_SECRET: Optional[str] = os.getenv("BETTER_AUTH_SECRET")

if not BETTER_AUTH_SECRET:
    raise RuntimeError(
        "BETTER_AUTH_SECRET environment variable is not set. "
        "This secret is required for JWT token verification and must match "
        "the secret used by Better Auth in the frontend."
    )


def verify_jwt_token(token: str) -> AuthUser:
    """
    Decode and verify a JWT token, returning the authenticated user.

    This function:
    1. Decodes the JWT token using the BETTER_AUTH_SECRET
    2. Verifies the token signature (HS256 algorithm)
    3. Validates token expiration (exp claim)
    4. Validates required claims (user_id, email, exp, iat, sub)
    5. Returns an AuthUser object with user_id and email

    Args:
        token: JWT token string (without "Bearer " prefix)

    Returns:
        AuthUser: Immutable object containing user_id and email

    Raises:
        AuthenticationError: If token is invalid, expired, or missing required claims

    Security:
        - Token signature is verified using constant-time comparison (PyJWT)
        - Expiration is automatically validated by PyJWT
        - Never logs the token or secret
        - Returns generic error messages
        - Logs authentication failures for security monitoring (T029)

    Example:
        try:
            user = verify_jwt_token("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...")
            print(f"Authenticated user: {user.email}")
        except AuthenticationError as e:
            print(f"Authentication failed: {e.detail}")
    """
    try:
        # Decode and verify JWT token
        # PyJWT automatically:
        # - Verifies signature using constant-time comparison
        # - Validates expiration (exp claim)
        # - Raises exceptions for invalid tokens
        payload = jwt.decode(
            token,
            BETTER_AUTH_SECRET,
            algorithms=["HS256"],  # Only allow HS256 algorithm
            options={
                "verify_signature": True,  # Verify token signature
                "verify_exp": True,  # Verify expiration
                "require": ["exp", "iat", "sub"],  # Require standard JWT claims
            }
        )

        # Validate payload structure using Pydantic
        # This ensures all required fields are present and have correct types
        token_data = TokenPayload(**payload)

        # Return immutable AuthUser object
        return AuthUser(
            user_id=token_data.user_id,
            email=token_data.email
        )

    except jwt.ExpiredSignatureError:
        # T027: Token has expired - return user-friendly message
        # T029: Log authentication failure without exposing token
        logger.warning(
            "Authentication failed: Token expired | "
            f"Timestamp: {datetime.utcnow().isoformat()} | "
            "Error: ExpiredSignatureError"
        )
        raise AuthenticationError(detail="Token expired")

    except jwt.InvalidTokenError as e:
        # T026: Invalid token format, signature, or structure
        # T029: Log authentication failure with error type
        logger.warning(
            "Authentication failed: Invalid token | "
            f"Timestamp: {datetime.utcnow().isoformat()} | "
            f"Error: {type(e).__name__}"
        )
        raise AuthenticationError(detail="Invalid token")

    except jwt.DecodeError:
        # Token cannot be decoded (malformed)
        # T029: Log authentication failure
        logger.warning(
            "Authentication failed: Malformed token | "
            f"Timestamp: {datetime.utcnow().isoformat()} | "
            "Error: DecodeError"
        )
        raise AuthenticationError(detail="Invalid token")

    except Exception as e:
        # T028: Catch any other validation errors (e.g., missing required claims)
        # T029: Log authentication failure with sanitized context
        logger.warning(
            "Authentication failed: Invalid token claims | "
            f"Timestamp: {datetime.utcnow().isoformat()} | "
            f"Error: {type(e).__name__}"
        )
        raise AuthenticationError(detail="Invalid token claims")
