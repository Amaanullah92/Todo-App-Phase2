"""
Pydantic schemas for authentication and JWT token handling.

This module defines:
- AuthUser: Immutable schema representing an authenticated user
- TokenPayload: Schema for decoded JWT token structure

These schemas are used for JWT token verification and user authentication
in the FastAPI backend.
"""

from pydantic import BaseModel, EmailStr, Field


class AuthUser(BaseModel):
    """
    Immutable schema representing an authenticated user extracted from JWT.

    This is the return type for authentication dependencies and represents
    the verified user identity after JWT token validation.

    Fields:
        user_id: Unique user identifier from JWT token
        email: User's email address from JWT token

    Configuration:
        frozen: True - Makes the model immutable after creation
    """

    user_id: str = Field(..., description="Unique user identifier")
    email: EmailStr = Field(..., description="User's email address")

    model_config = {
        "frozen": True  # Make immutable - cannot be modified after creation
    }


class TokenPayload(BaseModel):
    """
    Schema for decoded JWT token structure.

    Used internally for JWT verification to validate the token's claims
    and structure before extracting user information.

    Fields:
        user_id: Unique user identifier
        email: User's email address
        exp: Token expiration timestamp (Unix epoch)
        iat: Token issued-at timestamp (Unix epoch)
        sub: Token subject (typically user identifier)

    All fields are required for a valid JWT token.
    """

    user_id: str = Field(..., description="Unique user identifier")
    email: EmailStr = Field(..., description="User's email address")
    exp: int = Field(..., description="Token expiration timestamp (Unix epoch)")
    iat: int = Field(..., description="Token issued-at timestamp (Unix epoch)")
    sub: str = Field(..., description="Token subject (user identifier)")
