# Quickstart: Authentication & User Isolation

**Feature**: 002-auth-user-isolation
**Date**: 2026-02-01
**Purpose**: Developer guide for implementing JWT-based authentication in the TODO backend

## Prerequisites

- Python 3.11+ installed
- Existing backend from Spec 1 (001-backend-api-database)
- Better Auth configured in Next.js frontend (issues JWT tokens)
- Access to BETTER_AUTH_SECRET (shared secret between frontend and backend)

## Environment Setup

### 1. Install Dependencies

Add to `backend/requirements.txt`:
```txt
PyJWT==2.8.0
python-dotenv==1.0.0
```

Install:
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Update `backend/.env`:
```bash
# Existing variables
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# NEW: Authentication secret (must match Better Auth frontend)
BETTER_AUTH_SECRET=your-secret-key-here-must-match-frontend
```

Update `backend/.env.example`:
```bash
DATABASE_URL=postgresql://user:pass@host:5432/dbname
BETTER_AUTH_SECRET=your-secret-key-here-must-match-frontend
```

**CRITICAL**: The `BETTER_AUTH_SECRET` must be identical to the secret used by Better Auth in the Next.js frontend.

### 3. Verify Database Schema

Check if `tasks` table has `owner_id` column:
```bash
# Connect to your Neon database
psql $DATABASE_URL

# Check schema
\d tasks
```

If `owner_id` column is missing, run migration:
```sql
ALTER TABLE tasks ADD COLUMN owner_id VARCHAR(255) NOT NULL DEFAULT 'system';
CREATE INDEX idx_tasks_owner_id ON tasks(owner_id);
ALTER TABLE tasks ALTER COLUMN owner_id DROP DEFAULT;
```

## Implementation Overview

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Request Flow                         │
└─────────────────────────────────────────────────────────────┘

1. Client Request
   ↓
   Authorization: Bearer <JWT_TOKEN>
   ↓
2. FastAPI Endpoint
   ↓
   Depends(get_current_user)  ← Dependency Injection
   ↓
3. JWT Verification (auth/jwt_handler.py)
   ↓
   - Extract token from header
   - Verify signature with BETTER_AUTH_SECRET
   - Validate expiration
   - Extract user_id and email
   ↓
4. AuthUser Object Created
   ↓
   AuthUser(user_id="...", email="...")
   ↓
5. Endpoint Handler
   ↓
   - Receives AuthUser automatically
   - Filters queries by user_id
   - Enforces ownership
   ↓
6. Database Query
   ↓
   WHERE owner_id = {authenticated_user.user_id}
   ↓
7. Response (only user's data)
```

### Module Structure

```
backend/src/
├── auth/                          # NEW MODULE
│   ├── __init__.py
│   ├── jwt_handler.py             # JWT verification logic
│   ├── dependencies.py            # FastAPI auth dependencies
│   └── middleware.py              # Optional: global middleware
├── schemas/
│   └── auth.py                    # NEW: AuthUser, TokenPayload schemas
└── api/routes/
    └── tasks.py                   # MODIFY: Add auth dependency
```

## Implementation Steps

### Step 1: Create Authentication Schemas

**File**: `backend/src/schemas/auth.py`

```python
from pydantic import BaseModel, EmailStr

class AuthUser(BaseModel):
    """Authenticated user extracted from JWT token."""
    user_id: str
    email: EmailStr

    class Config:
        frozen = True  # Immutable

class TokenPayload(BaseModel):
    """JWT token payload structure."""
    user_id: str
    email: EmailStr
    exp: int
    iat: int
    sub: str
```

### Step 2: Implement JWT Verification

**File**: `backend/src/auth/jwt_handler.py`

```python
import jwt
from datetime import datetime
from fastapi import HTTPException, status
from ..schemas.auth import TokenPayload, AuthUser
import os

BETTER_AUTH_SECRET = os.getenv("BETTER_AUTH_SECRET")

if not BETTER_AUTH_SECRET:
    raise ValueError("BETTER_AUTH_SECRET environment variable not set")

class AuthenticationError(HTTPException):
    """Authentication failure exception."""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )

def verify_jwt_token(token: str) -> AuthUser:
    """
    Verify JWT token and extract user identity.

    Args:
        token: JWT token string (without "Bearer" prefix)

    Returns:
        AuthUser object with user_id and email

    Raises:
        AuthenticationError: If token is invalid, expired, or malformed
    """
    try:
        # Decode and verify token
        payload = jwt.decode(
            token,
            BETTER_AUTH_SECRET,
            algorithms=["HS256"],
            options={
                "verify_signature": True,
                "verify_exp": True,
                "require": ["user_id", "email", "exp"]
            }
        )

        # Validate payload structure
        token_data = TokenPayload(**payload)

        # Return authenticated user
        return AuthUser(
            user_id=token_data.user_id,
            email=token_data.email
        )

    except jwt.ExpiredSignatureError:
        raise AuthenticationError("Token expired")
    except jwt.InvalidTokenError:
        raise AuthenticationError("Invalid token")
    except Exception as e:
        raise AuthenticationError("Invalid token claims")
```

### Step 3: Create FastAPI Dependency

**File**: `backend/src/auth/dependencies.py`

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .jwt_handler import verify_jwt_token
from ..schemas.auth import AuthUser

# HTTP Bearer token extractor
security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> AuthUser:
    """
    FastAPI dependency to extract and verify authenticated user.

    Usage:
        @app.get("/api/tasks")
        async def list_tasks(current_user: AuthUser = Depends(get_current_user)):
            # current_user is automatically injected and verified
            pass

    Returns:
        AuthUser object with verified user identity

    Raises:
        HTTPException: 401 if authentication fails
    """
    token = credentials.credentials
    return verify_jwt_token(token)
```

### Step 4: Update Task Endpoints

**File**: `backend/src/api/routes/tasks.py` (modifications)

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from ...database.connection import get_session
from ...models.task import Task
from ...schemas.task import TaskCreate, TaskUpdate, TaskResponse
from ...schemas.auth import AuthUser
from ...auth.dependencies import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

@router.get("/", response_model=list[TaskResponse])
async def list_tasks(
    current_user: AuthUser = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """List all tasks for authenticated user."""
    statement = select(Task).where(Task.owner_id == current_user.user_id)
    tasks = session.exec(statement).all()
    return tasks

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    current_user: AuthUser = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Create a new task for authenticated user."""
    task = Task(
        **task_data.model_dump(),
        owner_id=current_user.user_id  # Set from authenticated user
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    current_user: AuthUser = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Get a specific task (must belong to authenticated user)."""
    statement = select(Task).where(
        Task.id == task_id,
        Task.owner_id == current_user.user_id
    )
    task = session.exec(statement).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    return task

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    current_user: AuthUser = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Update a task (must belong to authenticated user)."""
    statement = select(Task).where(
        Task.id == task_id,
        Task.owner_id == current_user.user_id
    )
    task = session.exec(statement).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    # Update fields
    for key, value in task_data.model_dump(exclude_unset=True).items():
        setattr(task, key, value)

    session.add(task)
    session.commit()
    session.refresh(task)
    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    current_user: AuthUser = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """Delete a task (must belong to authenticated user)."""
    statement = select(Task).where(
        Task.id == task_id,
        Task.owner_id == current_user.user_id
    )
    task = session.exec(statement).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )

    session.delete(task)
    session.commit()
```

## Testing

### Manual Testing with curl

```bash
# 1. Get JWT token from Better Auth (frontend login)
TOKEN="your-jwt-token-here"

# 2. Test authenticated request
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN"

# 3. Test unauthenticated request (should return 401)
curl -X GET http://localhost:8000/api/tasks

# 4. Test with invalid token (should return 401)
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer invalid-token"
```

### Automated Testing

**File**: `backend/tests/test_auth.py`

```python
import pytest
import jwt
import time
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def create_test_token(user_id: str, email: str, expired: bool = False) -> str:
    """Create a test JWT token."""
    payload = {
        "user_id": user_id,
        "email": email,
        "exp": int(time.time()) + (3600 if not expired else -3600),
        "iat": int(time.time()),
        "sub": user_id
    }
    return jwt.encode(payload, "test-secret", algorithm="HS256")

def test_authenticated_request():
    token = create_test_token("user-123", "test@example.com")
    response = client.get(
        "/api/tasks",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200

def test_missing_token():
    response = client.get("/api/tasks")
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

def test_expired_token():
    token = create_test_token("user-123", "test@example.com", expired=True)
    response = client.get(
        "/api/tasks",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 401
    assert "expired" in response.json()["detail"].lower()
```

## Troubleshooting

### Issue: "BETTER_AUTH_SECRET environment variable not set"
**Solution**: Ensure `.env` file exists and contains `BETTER_AUTH_SECRET=...`

### Issue: "Invalid token" errors with valid tokens
**Solution**: Verify `BETTER_AUTH_SECRET` matches between frontend and backend

### Issue: "Token expired" immediately after login
**Solution**: Check system clock synchronization between frontend and backend servers

### Issue: 403 Forbidden when accessing own tasks
**Solution**: Verify `owner_id` in database matches `user_id` from JWT token

## Next Steps

1. Run `/sp.tasks` to generate implementation task list
2. Delegate implementation to `secure-auth-handler` agent
3. Run tests to verify authentication and user isolation
4. Update frontend to include JWT tokens in API requests
