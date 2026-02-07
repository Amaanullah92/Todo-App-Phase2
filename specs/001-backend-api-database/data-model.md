# Data Model: Backend API & Database

**Feature**: Backend API & Database (001-backend-api-database)
**Date**: 2026-01-31
**Purpose**: Define database entities, fields, relationships, and validation rules

## Entity: Task

### Overview

The Task entity represents a todo item in the system. Each task belongs to exactly one user (identified by user_id) and contains a title, optional description, completion status, and timestamps.

### Fields

| Field | Type | Constraints | Default | Description |
|-------|------|-------------|---------|-------------|
| id | Integer | Primary Key, Auto-increment | Auto | Unique identifier for the task |
| title | String | Required, 1-500 chars, Non-whitespace | None | Task title/summary |
| description | String | Optional, Max 2000 chars | NULL | Detailed task description |
| completed | Boolean | Required | False | Task completion status |
| user_id | String | Required, Indexed | None | Owner identifier (user who created the task) |
| created_at | DateTime | Required, UTC | Current timestamp | When the task was created |
| updated_at | DateTime | Required, UTC | Current timestamp | When the task was last modified |

### Validation Rules

**Title Validation**:
- MUST NOT be empty or null
- MUST contain at least one non-whitespace character
- MUST NOT exceed 500 characters
- Leading/trailing whitespace SHOULD be trimmed

**Description Validation**:
- MAY be null or empty
- MUST NOT exceed 2000 characters when provided
- No whitespace trimming (preserve user formatting)

**Completed Validation**:
- MUST be boolean (true/false)
- Defaults to false on creation
- Can be toggled via PATCH endpoint

**User ID Validation**:
- MUST NOT be empty or null
- Format validation deferred (treated as opaque string)
- Used for query filtering (all operations scoped to user_id)

**Timestamp Validation**:
- MUST be UTC datetime
- created_at set automatically on insert
- updated_at set automatically on insert and update
- Read-only (not modifiable via API)

### Database Schema (PostgreSQL)

```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    user_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Index for user_id queries (most common access pattern)
CREATE INDEX idx_tasks_user_id ON tasks(user_id);

-- Composite index for user_id + id lookups
CREATE INDEX idx_tasks_user_id_id ON tasks(user_id, id);

-- Trigger to auto-update updated_at on row modification
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON tasks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

### SQLModel Definition

```python
from datetime import datetime
from typing import Optional
from sqlmodel import Field, SQLModel

class Task(SQLModel, table=True):
    """
    Task entity representing a todo item.

    Each task belongs to a single user and contains a title,
    optional description, completion status, and timestamps.
    """
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=500, nullable=False)
    description: Optional[str] = Field(default=None, max_length=2000)
    completed: bool = Field(default=False, nullable=False)
    user_id: str = Field(max_length=255, nullable=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )
```

### Pydantic Schemas

**Request Schemas** (for API input validation):

```python
from pydantic import BaseModel, Field, field_validator

class TaskCreate(BaseModel):
    """Schema for creating a new task."""
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = Field(None, max_length=2000)

    @field_validator('title')
    def title_not_whitespace(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Title cannot be only whitespace')
        return v.strip()

class TaskUpdate(BaseModel):
    """Schema for updating an existing task."""
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = Field(None, max_length=2000)

    @field_validator('title')
    def title_not_whitespace(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError('Title cannot be only whitespace')
        return v.strip() if v else None

class TaskComplete(BaseModel):
    """Schema for toggling task completion status."""
    completed: bool
```

**Response Schema** (for API output):

```python
class TaskResponse(BaseModel):
    """Schema for task responses."""
    id: int
    title: str
    description: Optional[str]
    completed: bool
    user_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True  # Enable ORM mode for SQLModel compatibility
```

### State Transitions

**Task Lifecycle**:

1. **Created** → Task created with completed=False
2. **Active** → Task exists with completed=False (can be updated)
3. **Completed** → Task marked with completed=True (can be toggled back)
4. **Deleted** → Task permanently removed from database

**Completion Toggle**:
- False → True: Mark task as complete
- True → False: Mark task as incomplete (reopen)
- No restrictions on toggle frequency

### Relationships

**Current**: No relationships (single entity)

**Future Considerations** (out of scope for this spec):
- User entity (when authentication is added)
- Task categories/tags (if added)
- Task comments/attachments (if added)

### Query Patterns

**Primary Access Patterns**:

1. **List all tasks for a user**:
   ```sql
   SELECT * FROM tasks WHERE user_id = ? ORDER BY created_at ASC;
   ```

2. **Get specific task for a user**:
   ```sql
   SELECT * FROM tasks WHERE id = ? AND user_id = ?;
   ```

3. **Create task**:
   ```sql
   INSERT INTO tasks (title, description, completed, user_id, created_at, updated_at)
   VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);
   ```

4. **Update task**:
   ```sql
   UPDATE tasks SET title = ?, description = ?, updated_at = CURRENT_TIMESTAMP
   WHERE id = ? AND user_id = ?;
   ```

5. **Toggle completion**:
   ```sql
   UPDATE tasks SET completed = ?, updated_at = CURRENT_TIMESTAMP
   WHERE id = ? AND user_id = ?;
   ```

6. **Delete task**:
   ```sql
   DELETE FROM tasks WHERE id = ? AND user_id = ?;
   ```

**Index Usage**:
- `idx_tasks_user_id`: Used for listing all user tasks
- `idx_tasks_user_id_id`: Used for single task lookups (composite index)

### Data Integrity

**Constraints**:
- Primary key ensures unique task IDs
- NOT NULL constraints prevent missing required fields
- Default values ensure consistent state
- Indexes ensure query performance

**Isolation**:
- All queries MUST include user_id in WHERE clause
- No foreign key to users table (authentication deferred)
- Cross-user access prevented by query filtering

**Concurrency**:
- Last-write-wins strategy (no optimistic locking)
- updated_at timestamp tracks last modification
- No conflict detection or resolution

### Migration Strategy

**Initial Schema Creation**:
- Use SQLModel's `create_all()` for development
- Use Alembic for production migrations (recommended)
- Schema version tracked in migrations table

**Future Schema Changes**:
- Add columns with DEFAULT values to avoid breaking changes
- Use ALTER TABLE for non-breaking changes
- Create new tables for new entities
- Never drop columns without migration plan

## Summary

The Task entity is a simple, self-contained model with clear validation rules and query patterns. All operations are scoped to user_id for data isolation. The schema is designed for easy extension when authentication and additional features are added in future specifications.
