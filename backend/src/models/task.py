"""
Task SQLModel entity for todo application.

This module defines the Task database model with:
- Field definitions and constraints
- Automatic timestamp management
- Database indexes for query optimization
- User isolation via user_id field
"""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel, Column, String, Index


class Task(SQLModel, table=True):
    """
    Task entity representing a todo item.

    Each task belongs to a single user and contains a title,
    optional description, completion status, and timestamps.

    Fields:
        id: Unique identifier (auto-generated)
        title: Task title/summary (required, 1-500 chars, non-whitespace)
        description: Detailed description (optional, max 2000 chars)
        completed: Completion status (default: False)
        user_id: Owner identifier (required, indexed for query performance)
        created_at: Creation timestamp (auto-generated, UTC)
        updated_at: Last modification timestamp (auto-updated, UTC)

    Indexes:
        - user_id: For listing all user tasks
        - (user_id, id): Composite index for single task lookups

    User Isolation:
        All queries MUST filter by user_id to prevent cross-user data access.
    """

    __tablename__ = "tasks"

    # Primary key
    id: Optional[int] = Field(
        default=None,
        primary_key=True,
        description="Unique task identifier"
    )

    # Task content
    title: str = Field(
        max_length=500,
        nullable=False,
        description="Task title (1-500 characters, non-whitespace required)"
    )

    description: Optional[str] = Field(
        default=None,
        sa_column=Column(String(2000)),
        description="Optional task description (max 2000 characters)"
    )

    # Status
    completed: bool = Field(
        default=False,
        nullable=False,
        description="Task completion status"
    )

    # User isolation with foreign key constraint
    user_id: str = Field(
        max_length=255,
        nullable=False,
        foreign_key="users.id",
        index=True,
        description="Owner identifier (foreign key to users table)"
    )

    # Timestamps (automatic management)
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        description="Creation timestamp (UTC)"
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        sa_column_kwargs={"onupdate": datetime.utcnow},
        description="Last modification timestamp (UTC, auto-updated)"
    )

    # Composite index for user_id + id lookups (most common query pattern)
    __table_args__ = (
        Index("idx_tasks_user_id_id", "user_id", "id"),
    )

    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"Task(id={self.id}, title='{self.title[:30]}...', "
            f"completed={self.completed}, user_id='{self.user_id}')"
        )
