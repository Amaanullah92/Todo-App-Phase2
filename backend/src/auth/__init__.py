"""
Authentication module for JWT token verification and user authentication.

This module provides:
- jwt_handler: JWT token verification and AuthenticationError exception
- dependencies: FastAPI dependencies for protected routes

Usage:
    from auth.dependencies import get_current_user
    from auth.jwt_handler import AuthenticationError
"""

from .jwt_handler import AuthenticationError, verify_jwt_token
from .dependencies import get_current_user

__all__ = [
    "AuthenticationError",
    "verify_jwt_token",
    "get_current_user",
]
