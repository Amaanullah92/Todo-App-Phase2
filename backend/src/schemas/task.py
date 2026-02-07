"""
Pydantic schemas for Task API request/response validation.

This module defines:
- TaskCreate: Schema for creating new tasks
- TaskUpdate: Schema for updating existing tasks
- TaskComplete: Schema for toggling task completion
- TaskResponse: Schema for task API responses

All schemas include field validation following the data model specification.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class TaskCreate(BaseModel):
    """
    Schema for creating a new task.

    Fields:
        title: Task title (required, 1-500 chars, non-whitespace)
        description: Optional task description (max 2000 chars)

    Validation:
        - Title must contain at least one non-whitespace character
        - Leading/trailing whitespace is automatically stripped from title
    """

    title: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Task title (1-500 characters, non-whitespace required)"
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Optional task description (max 2000 characters)"
    )

    @field_validator('title')
    @classmethod
    def title_not_whitespace(cls, v: str) -> str:
        """
        Validate that title contains non-whitespace characters.

        Args:
            v: Title string to validate

        Returns:
            str: Stripped title string

        Raises:
            ValueError: If title is only whitespace
        """
        if not v.strip():
            raise ValueError('Title cannot be only whitespace')
        return v.strip()


class TaskUpdate(BaseModel):
    """
    Schema for updating an existing task.

    Fields:
        title: Updated task title (optional, 1-500 chars if provided)
        description: Updated task description (optional, max 2000 chars)

    Validation:
        - If title is provided, it must contain at least one non-whitespace character
        - Leading/trailing whitespace is automatically stripped from title
    """

    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=500,
        description="Updated task title (1-500 characters, non-whitespace required)"
    )
    description: Optional[str] = Field(
        None,
        max_length=2000,
        description="Updated task description (max 2000 characters)"
    )

    @field_validator('title')
    @classmethod
    def title_not_whitespace(cls, v: Optional[str]) -> Optional[str]:
        """
        Validate that title contains non-whitespace characters if provided.

        Args:
            v: Title string to validate (may be None)

        Returns:
            Optional[str]: Stripped title string or None

        Raises:
            ValueError: If title is provided but only contains whitespace
        """
        if v is not None and not v.strip():
            raise ValueError('Title cannot be only whitespace')
        return v.strip() if v else None


class TaskComplete(BaseModel):
    """
    Schema for toggling task completion status.

    Fields:
        completed: New completion status (required boolean)
    """

    completed: bool = Field(
        ...,
        description="New completion status (true=completed, false=incomplete)"
    )


class TaskResponse(BaseModel):
    """
    Schema for task API responses.

    Includes all Task model fields for complete representation.

    Fields:
        id: Unique task identifier
        title: Task title
        description: Optional task description
        completed: Task completion status
        user_id: Owner identifier
        created_at: Creation timestamp (UTC)
        updated_at: Last modification timestamp (UTC)

    Configuration:
        from_attributes: Enables ORM mode for SQLModel compatibility
    """

    id: int = Field(..., description="Unique task identifier")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Optional task description")
    completed: bool = Field(..., description="Task completion status")
    user_id: str = Field(..., description="Owner identifier")
    created_at: datetime = Field(..., description="Creation timestamp (UTC)")
    updated_at: datetime = Field(..., description="Last modification timestamp (UTC)")

    model_config = {
        "from_attributes": True  # Enable ORM mode for SQLModel compatibility
    }
