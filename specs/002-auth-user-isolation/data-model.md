# Data Model: Authentication & User Isolation

**Feature**: 002-auth-user-isolation
**Date**: 2026-02-01
**Purpose**: Define data structures, schemas, and entity relationships for JWT authentication

## Overview

This feature introduces authentication-related data structures without adding new database tables. It defines runtime representations of authenticated users and specifies requirements for existing Task model to support user isolation.

## Entities

### 1. JWT Token (Runtime Structure)

**Type**: Runtime data structure (not persisted)
**Source**: Better Auth (Next.js frontend)
**Format**: JSON Web Token (JWT) - `header.payload.signature`

**Token Payload Structure**:
```python
{
    "user_id": str,      # Unique user identifier (UUID or string)
    "email": str,        # User's email address
    "exp": int,          # Expiration timestamp (Unix epoch)
    "iat": int,          # Issued at timestamp (Unix epoch)
    "sub": str           # Subject (typically same as user_id)
}
```

**Validation Rules**:
- Token MUST have valid signature (verified using BETTER_AUTH_SECRET)
- Token MUST NOT be expired (exp > current_time)
- Token MUST contain required claims: user_id, email, exp
- Token format MUST be `Bearer {token}` in Authorization header

**State Transitions**: N/A (stateless, validated per request)

### 2. AuthUser (Runtime Schema)

**Type**: Pydantic model (runtime representation)
**Purpose**: Represents verified user identity extracted from valid JWT
**Lifecycle**: Created per request after JWT verification, discarded after response

**Schema Definition**:
```python
from pydantic import BaseModel, EmailStr

class AuthUser(BaseModel):
    """Represents an authenticated user extracted from JWT token."""
    user_id: str
    email: EmailStr

    class Config:
        frozen = True  # Immutable after creation
```

**Validation Rules**:
- `user_id`: Required, non-empty string
- `email`: Required, valid email format

**Usage Context**:
- Injected into FastAPI endpoints via dependency injection
- Used for filtering database queries by user_id
- Used for authorization checks (ownership validation)

### 3. Task (Database Model - Modified)

**Type**: SQLModel (database table)
**Table Name**: `tasks`
**Modification**: Ensure `owner_id` or `user_id` column exists

**Required Schema**:
```python
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class Task(SQLModel, table=True):
    """Task entity with user ownership."""
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None)
    completed: bool = Field(default=False)
    owner_id: str = Field(index=True)  # CRITICAL: User ownership
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

**Validation Rules**:
- `owner_id`: Required, non-empty string, indexed for query performance
- `owner_id` MUST match authenticated user's `user_id` for all operations
- All queries MUST filter by `owner_id`

**Relationships**:
- `owner_id` references user identity from JWT (no foreign key constraint needed)
- One user can have many tasks (1:N relationship)

**State Transitions**:
- Create: `owner_id` set from authenticated user's `user_id`
- Read: Filter by `owner_id == authenticated_user.user_id`
- Update: Verify `owner_id == authenticated_user.user_id` before update
- Delete: Verify `owner_id == authenticated_user.user_id` before delete

### 4. TokenPayload (Internal Schema)

**Type**: Pydantic model (internal use)
**Purpose**: Type-safe representation of decoded JWT payload

**Schema Definition**:
```python
from pydantic import BaseModel, EmailStr

class TokenPayload(BaseModel):
    """Decoded JWT token payload."""
    user_id: str
    email: EmailStr
    exp: int
    iat: int
    sub: str
```

**Validation Rules**:
- All fields required
- `exp` must be future timestamp
- `email` must be valid email format

**Usage Context**:
- Internal to JWT verification logic
- Converted to `AuthUser` for endpoint injection

## Schema Relationships

```
┌─────────────────┐
│  Better Auth    │
│  (Frontend)     │
└────────┬────────┘
         │ Issues JWT
         ▼
┌─────────────────┐
│   JWT Token     │ ──decode──> ┌──────────────┐
│  (Authorization │              │ TokenPayload │
│     Header)     │              └──────┬───────┘
└─────────────────┘                     │ extract
                                        ▼
                                ┌──────────────┐
                                │   AuthUser   │
                                └──────┬───────┘
                                       │ filters by user_id
                                       ▼
                                ┌──────────────┐
                                │     Task     │
                                │ (owner_id)   │
                                └──────────────┘
```

## Database Schema Changes

### Required Migration

**Check if `owner_id` column exists in `tasks` table**:
```sql
-- Check existing schema
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'tasks' AND column_name IN ('owner_id', 'user_id');
```

**If missing, add `owner_id` column**:
```sql
-- Add owner_id column
ALTER TABLE tasks
ADD COLUMN owner_id VARCHAR(255) NOT NULL DEFAULT 'system';

-- Create index for query performance
CREATE INDEX idx_tasks_owner_id ON tasks(owner_id);

-- Remove default after backfilling existing data
ALTER TABLE tasks ALTER COLUMN owner_id DROP DEFAULT;
```

**Backfill Strategy** (if existing tasks present):
- Option 1: Assign all existing tasks to a system/admin user
- Option 2: Delete existing tasks (acceptable for development)
- Option 3: Prompt for user assignment during migration

## API Request/Response Schemas

### Authentication Error Response

```python
from pydantic import BaseModel

class ErrorResponse(BaseModel):
    """Standard error response."""
    detail: str

# Examples:
# 401 Unauthorized
{
    "detail": "Authentication required"
}

# 401 Unauthorized (invalid token)
{
    "detail": "Invalid token"
}

# 401 Unauthorized (expired)
{
    "detail": "Token expired"
}

# 403 Forbidden
{
    "detail": "Access denied"
}
```

### Task Response Schema (Unchanged)

```python
from pydantic import BaseModel
from datetime import datetime

class TaskResponse(BaseModel):
    """Task response schema (unchanged from Spec 1)."""
    id: int
    title: str
    description: str | None
    completed: bool
    created_at: datetime
    updated_at: datetime

    # Note: owner_id is NOT exposed in API responses
    # (internal field for filtering only)
```

## Validation Rules Summary

| Entity | Field | Validation | Enforcement Point |
|--------|-------|------------|-------------------|
| JWT Token | signature | Valid HMAC-SHA256 | JWT verification |
| JWT Token | exp | Future timestamp | JWT verification |
| JWT Token | user_id | Non-empty string | JWT verification |
| JWT Token | email | Valid email format | JWT verification |
| AuthUser | user_id | Non-empty string | Pydantic validation |
| AuthUser | email | Valid email format | Pydantic validation |
| Task | owner_id | Matches auth user_id | Database query filter |
| Task | owner_id | Non-empty string | SQLModel validation |

## Security Constraints

1. **No Trust of Client Data**: Never accept `user_id` from request body or path parameters
2. **Always Filter by owner_id**: Every database query MUST include `WHERE owner_id = {authenticated_user.user_id}`
3. **Ownership Verification**: Before update/delete, verify task exists AND belongs to authenticated user
4. **No owner_id in Responses**: Don't expose `owner_id` in API responses (internal field only)

## Testing Data Fixtures

```python
# Test fixtures for authentication testing

VALID_JWT_PAYLOAD = {
    "user_id": "user-123",
    "email": "test@example.com",
    "exp": int(time.time()) + 3600,  # 1 hour from now
    "iat": int(time.time()),
    "sub": "user-123"
}

EXPIRED_JWT_PAYLOAD = {
    "user_id": "user-123",
    "email": "test@example.com",
    "exp": int(time.time()) - 3600,  # 1 hour ago
    "iat": int(time.time()) - 7200,
    "sub": "user-123"
}

TEST_USERS = {
    "user_a": AuthUser(user_id="user-a", email="usera@example.com"),
    "user_b": AuthUser(user_id="user-b", email="userb@example.com")
}

TEST_TASKS = [
    Task(id=1, title="User A Task 1", owner_id="user-a", completed=False),
    Task(id=2, title="User A Task 2", owner_id="user-a", completed=True),
    Task(id=3, title="User B Task 1", owner_id="user-b", completed=False),
]
```

## Next Steps

1. Create API contracts in `contracts/auth-api.yaml`
2. Create developer quickstart guide in `quickstart.md`
3. Update agent context with new schemas and patterns
4. Generate implementation tasks in Phase 2
