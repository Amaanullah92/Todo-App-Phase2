# Research: Authentication & User Isolation

**Feature**: 002-auth-user-isolation
**Date**: 2026-02-01
**Purpose**: Document technical research, decisions, and best practices for implementing JWT-based authentication in FastAPI

## Research Areas

### 1. JWT Verification in Python/FastAPI

**Decision**: Use PyJWT library for JWT decoding and verification

**Rationale**:
- Industry-standard library with 10k+ GitHub stars
- Supports all standard JWT algorithms (HS256, RS256, etc.)
- Built-in signature verification and expiration validation
- Well-documented and actively maintained
- Native Python implementation (no external dependencies)

**Alternatives Considered**:
- `python-jose`: More features but heavier dependency footprint
- `authlib`: Full OAuth/OIDC suite, overkill for JWT-only verification
- Manual implementation: Security risk, not recommended

**Implementation Pattern**:
```python
import jwt
from datetime import datetime

def verify_jwt(token: str, secret: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],  # Better Auth default
            options={
                "verify_signature": True,
                "verify_exp": True,
                "require": ["user_id", "email", "exp"]
            }
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise AuthenticationError("Token expired")
    except jwt.InvalidTokenError:
        raise AuthenticationError("Invalid token")
```

### 2. FastAPI Authentication Patterns

**Decision**: Use FastAPI Dependency Injection for authentication

**Rationale**:
- Declarative and reusable across all endpoints
- Automatic OpenAPI documentation generation
- Type-safe with Pydantic models
- Testable in isolation
- Follows FastAPI best practices

**Alternatives Considered**:
- Middleware: Global but harder to exclude specific endpoints
- Decorator pattern: Not idiomatic for FastAPI
- Manual checks in each endpoint: Code duplication, error-prone

**Implementation Pattern**:
```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> AuthUser:
    token = credentials.credentials
    payload = verify_jwt(token, settings.BETTER_AUTH_SECRET)
    return AuthUser(
        user_id=payload["user_id"],
        email=payload["email"]
    )

# Usage in endpoint
@app.get("/api/tasks")
async def list_tasks(current_user: AuthUser = Depends(get_current_user)):
    # current_user is automatically injected and verified
    return await get_user_tasks(current_user.user_id)
```

### 3. Better Auth JWT Token Structure

**Research Findings**:
- Better Auth issues standard JWT tokens with HS256 algorithm by default
- Token structure: `header.payload.signature` (base64url encoded)
- Standard claims included:
  - `user_id`: Unique user identifier (string or UUID)
  - `email`: User's email address
  - `exp`: Expiration timestamp (Unix epoch)
  - `iat`: Issued at timestamp (Unix epoch)
  - `sub`: Subject (typically same as user_id)

**Decision**: Extract `user_id` and `email` as minimum required claims

**Rationale**:
- `user_id` is required for database query filtering
- `email` provides additional identity verification
- `exp` is automatically validated by PyJWT
- Other claims (iat, sub) are optional for our use case

### 4. Error Handling and HTTP Status Codes

**Decision**: Use specific HTTP status codes for different failure scenarios

**Status Code Mapping**:
- `401 Unauthorized`: Missing token, invalid signature, expired token, malformed token
- `403 Forbidden`: Valid authentication but insufficient permissions (cross-user access)
- `422 Unprocessable Entity`: Invalid request body (validation errors)
- `500 Internal Server Error`: Unexpected server errors (logged but not exposed)

**Rationale**:
- Follows HTTP specification semantics
- Enables client-side error handling logic
- Security best practice: don't leak internal details
- Aligns with FastAPI default error responses

**Implementation Pattern**:
```python
class AuthenticationError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )

class AuthorizationError(HTTPException):
    def __init__(self, detail: str = "Access denied"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )
```

### 5. Database Query Filtering for User Isolation

**Decision**: Filter all queries by authenticated user_id at the SQLModel query level

**Rationale**:
- Enforces isolation at data access layer
- Prevents accidental data leakage
- Single source of truth for ownership
- Testable with database fixtures

**Implementation Pattern**:
```python
from sqlmodel import select, Session

async def get_user_tasks(user_id: str, session: Session):
    statement = select(Task).where(Task.owner_id == user_id)
    results = session.exec(statement)
    return results.all()

async def get_task_by_id(task_id: int, user_id: str, session: Session):
    statement = select(Task).where(
        Task.id == task_id,
        Task.owner_id == user_id  # Critical: enforce ownership
    )
    result = session.exec(statement).first()
    if not result:
        raise AuthorizationError("Access denied")
    return result
```

### 6. Environment Configuration

**Decision**: Load BETTER_AUTH_SECRET from environment variable using python-dotenv

**Rationale**:
- Prevents hardcoded secrets in code
- Supports different secrets per environment (dev, staging, prod)
- Standard practice for 12-factor apps
- Compatible with deployment platforms (Docker, Kubernetes, serverless)

**Implementation Pattern**:
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    BETTER_AUTH_SECRET: str
    DATABASE_URL: str

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

**Environment File Structure**:
```bash
# .env.example
BETTER_AUTH_SECRET=your-secret-key-here-must-match-frontend
DATABASE_URL=postgresql://user:pass@host:5432/dbname
```

### 7. Testing Strategy

**Decision**: Multi-layer testing approach

**Test Layers**:
1. **Unit Tests**: JWT verification logic in isolation
2. **Integration Tests**: Authentication dependency with mock tokens
3. **End-to-End Tests**: Full request flow with real JWT tokens
4. **Security Tests**: Cross-user access attempts, token tampering

**Testing Tools**:
- `pytest`: Test framework
- `pytest-asyncio`: Async test support
- `httpx`: HTTP client for API testing
- `freezegun`: Time manipulation for token expiration tests

**Sample Test Structure**:
```python
import pytest
from fastapi.testclient import TestClient

def test_authenticated_request_success(client: TestClient, valid_token: str):
    response = client.get(
        "/api/tasks",
        headers={"Authorization": f"Bearer {valid_token}"}
    )
    assert response.status_code == 200

def test_missing_token_returns_401(client: TestClient):
    response = client.get("/api/tasks")
    assert response.status_code == 401

def test_cross_user_access_returns_403(client: TestClient, user_a_token: str):
    # Create task as user B
    task_id = create_task_as_user_b()

    # Try to access as user A
    response = client.get(
        f"/api/tasks/{task_id}",
        headers={"Authorization": f"Bearer {user_a_token}"}
    )
    assert response.status_code == 403
```

## Key Decisions Summary

| Decision Area | Choice | Rationale |
|---------------|--------|-----------|
| JWT Library | PyJWT 2.8+ | Industry standard, lightweight, secure |
| Auth Pattern | FastAPI Dependency Injection | Declarative, reusable, type-safe |
| Token Claims | user_id, email, exp | Minimum required for identity and filtering |
| Error Codes | 401 (auth), 403 (authz) | HTTP spec compliance, clear semantics |
| Query Filtering | SQLModel WHERE clause | Enforces isolation at data layer |
| Secret Management | Environment variables | 12-factor app, deployment-friendly |
| Testing | Multi-layer (unit, integration, e2e) | Comprehensive coverage, security validation |

## Security Considerations

1. **Timing Attacks**: PyJWT uses constant-time comparison for signature verification
2. **Token Expiration**: Strictly enforced, no grace periods
3. **Secret Rotation**: Document process for rotating BETTER_AUTH_SECRET (requires frontend coordination)
4. **Logging**: Log authentication failures for security monitoring (without exposing tokens)
5. **HTTPS**: Mandatory in production to prevent token interception
6. **CORS**: Configure properly to prevent unauthorized origins

## Dependencies to Add

```txt
# requirements.txt additions
PyJWT==2.8.0
python-dotenv==1.0.0
```

## Next Steps

1. Phase 1: Create data-model.md (document AuthUser schema, Task model updates)
2. Phase 1: Create contracts/auth-api.yaml (OpenAPI spec for auth responses)
3. Phase 1: Create quickstart.md (developer setup guide)
4. Phase 1: Update agent context with new technologies
5. Phase 2: Generate tasks.md with implementation tasks
