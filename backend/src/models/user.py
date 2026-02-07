"""
User model for referential integrity and user lifecycle management.

This module provides:
- User entity with minimal required fields
- Better Auth remains the source of truth for user data
- Backend maintains user references for foreign key constraints
- Supports soft deletes and activity tracking
"""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    """
    User reference table for database referential integrity.

    This table maintains minimal user data for:
    - Foreign key constraints from tasks to users
    - Cascading deletes when users are removed
    - Activity tracking (last_seen)
    - Soft delete support (is_active flag)

    Note: Better Auth is the authoritative source for user data.
    This table only stores what's needed for backend operations.

    Attributes:
        id: User identifier from Better Auth JWT (primary key)
        email: User's email address (indexed for lookups)
        created_at: Timestamp when user first authenticated
        last_seen: Timestamp of most recent authentication
        is_active: Soft delete flag (False = deleted user)
    """
    __tablename__ = "users"

    id: str = Field(
        primary_key=True,
        description="User ID from Better Auth JWT token"
    )
    email: str = Field(
        index=True,
        max_length=255,
        description="User's email address"
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp when user first authenticated with backend"
    )
    last_seen: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp of most recent authentication"
    )
    is_active: bool = Field(
        default=True,
        description="Soft delete flag - False indicates deleted user"
    )

    class Config:
        """SQLModel configuration."""
        json_schema_extra = {
            "example": {
                "id": "user-123-abc",
                "email": "user@example.com",
                "created_at": "2026-02-01T10:00:00Z",
                "last_seen": "2026-02-01T15:30:00Z",
                "is_active": True
            }
        }
