# Research: Backend API & Database

**Feature**: Backend API & Database (001-backend-api-database)
**Date**: 2026-01-31
**Purpose**: Document technology decisions, best practices, and implementation patterns for the backend API

## Technology Stack Decisions

### Backend Framework: FastAPI

**Decision**: Use FastAPI 0.109+ as the web framework

**Rationale**:
- Native async/await support for high concurrency
- Automatic OpenAPI documentation generation
- Built-in request/response validation via Pydantic
- Type hints throughout for better IDE support and error detection
- Excellent performance (comparable to Node.js and Go)
- Strong ecosystem for PostgreSQL integration

**Alternatives Considered**:
- Django REST Framework: More batteries-included but heavier, slower, and less modern async support
- Flask: Lighter but requires more manual setup for validation and documentation
- FastAPI chosen for: performance, modern Python features, automatic API docs, and validation

### ORM: SQLModel

**Decision**: Use SQLModel 0.0.14+ for database modeling

**Rationale**:
- Combines SQLAlchemy (mature ORM) with Pydantic (validation)
- Single model definition serves as both database model and API schema
- Type-safe queries with full IDE autocomplete
- Seamless integration with FastAPI
- Reduces code duplication between DB models and API schemas

**Alternatives Considered**:
- Pure SQLAlchemy: More verbose, requires separate Pydantic models
- Tortoise ORM: Less mature, smaller ecosystem
- SQLModel chosen for: type safety, reduced boilerplate, FastAPI integration

### Database: Neon Serverless PostgreSQL

**Decision**: Use Neon Serverless PostgreSQL (cloud-hosted)

**Rationale**:
- Serverless architecture with automatic scaling
- Connection pooling built-in (critical for serverless backends)
- PostgreSQL compatibility (mature, reliable, ACID compliant)
- Instant branching for development/testing
- Cost-effective for variable workloads

**Connection Pattern**:
- Use connection pooling via psycopg2 or asyncpg
- Environment-based connection string (DATABASE_URL)
- Connection lifecycle managed by FastAPI lifespan events
- No persistent connections (stateless backend requirement)

### Testing Framework: pytest

**Decision**: Use pytest 7.4+ with httpx for API testing

**Rationale**:
- Industry standard for Python testing
- Excellent fixture system for test setup/teardown
- httpx provides async HTTP client for FastAPI testing
- TestClient from FastAPI for synchronous testing
- Clear assertion syntax and detailed failure reports

**Test Strategy**:
- Contract tests: Verify API adheres to OpenAPI spec
- Integration tests: End-to-end CRUD operations with real database
- Unit tests: Model validation and business logic

## Best Practices Research

### Database Connection Management

**Pattern**: FastAPI Lifespan Events

```python
# Recommended approach for Neon Serverless PostgreSQL
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlmodel import create_engine, Session

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create engine with connection pooling
    engine = create_engine(
        DATABASE_URL,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True  # Verify connections before use
    )
    yield
    # Shutdown: Close connections
    engine.dispose()
```

**Key Considerations**:
- Use `pool_pre_ping=True` to handle stale connections in serverless environment
- Keep pool size small (5-10) for serverless to avoid connection exhaustion
- Use environment variables for connection strings (never hardcode)

### User Isolation Pattern

**Pattern**: Query Filtering by user_id

```python
# Every query MUST filter by user_id from URL path
def get_user_tasks(user_id: str, session: Session):
    return session.query(Task).filter(Task.user_id == user_id).all()

def get_user_task(user_id: str, task_id: int, session: Session):
    task = session.query(Task).filter(
        Task.id == task_id,
        Task.user_id == user_id  # Critical: prevents cross-user access
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
```

**Key Considerations**:
- Always include user_id in WHERE clause
- Return 404 (not 403) for cross-user access to avoid information leakage
- Never trust task_id alone - always verify ownership

### Error Handling Strategy

**Pattern**: Consistent HTTP Status Codes

- **200 OK**: Successful GET, PUT, PATCH
- **201 Created**: Successful POST
- **204 No Content**: Successful DELETE
- **404 Not Found**: Resource doesn't exist or user doesn't own it
- **422 Unprocessable Entity**: Validation error (Pydantic handles automatically)
- **500 Internal Server Error**: Unexpected errors (database failures, etc.)

**Implementation**:
```python
from fastapi import HTTPException

# FastAPI + Pydantic handle 422 automatically
# Manual 404 for missing resources
if not task:
    raise HTTPException(status_code=404, detail="Task not found")

# 500 for unexpected errors (FastAPI handles automatically)
# Log errors but don't expose internal details to client
```

### Validation Patterns

**Pattern**: Pydantic Models for Request/Response

```python
from pydantic import BaseModel, Field, field_validator

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    description: str | None = Field(None, max_length=2000)

    @field_validator('title')
    def title_not_whitespace(cls, v):
        if not v.strip():
            raise ValueError('Title cannot be only whitespace')
        return v.strip()
```

**Key Considerations**:
- Use Field constraints for length validation
- Custom validators for business rules (whitespace check)
- Pydantic automatically returns 422 with detailed error messages
- Separate schemas for Create, Update, and Response

### Timestamp Management

**Pattern**: Automatic Timestamps with SQLModel

```python
from datetime import datetime
from sqlmodel import Field, SQLModel

class Task(SQLModel, table=True):
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )
```

**Key Considerations**:
- Use `default_factory` not `default` for mutable defaults
- Use UTC timestamps for consistency
- Database-level `onupdate` ensures updated_at changes on every modification

## Implementation Approach

### Phase Sequence

1. **Database Setup**: Create engine, connection, and session management
2. **Model Definition**: Define Task SQLModel with all fields and constraints
3. **Schema Definition**: Create Pydantic schemas for request/response validation
4. **Endpoint Implementation**: Implement 6 REST endpoints in order of priority:
   - POST /api/{user_id}/tasks (create)
   - GET /api/{user_id}/tasks (list all)
   - GET /api/{user_id}/tasks/{id} (get one)
   - PUT /api/{user_id}/tasks/{id} (update)
   - PATCH /api/{user_id}/tasks/{id}/complete (toggle completion)
   - DELETE /api/{user_id}/tasks/{id} (delete)
5. **Testing**: Write contract, integration, and unit tests

### Dependency Injection Pattern

**Pattern**: FastAPI Depends for Database Sessions

```python
from fastapi import Depends
from sqlmodel import Session

def get_session():
    with Session(engine) as session:
        yield session

@app.get("/api/{user_id}/tasks")
def get_tasks(user_id: str, session: Session = Depends(get_session)):
    # Session automatically closed after request
    return session.query(Task).filter(Task.user_id == user_id).all()
```

**Key Considerations**:
- Use dependency injection for database sessions
- Sessions automatically closed after request (no leaks)
- Testable: can override get_session in tests

## Environment Configuration

### Required Environment Variables

```bash
# .env.example
DATABASE_URL=postgresql://user:password@host:5432/dbname
ENVIRONMENT=development  # development, staging, production
LOG_LEVEL=INFO
```

**Key Considerations**:
- Never commit actual .env file (add to .gitignore)
- Use .env.example as template
- Validate required variables on startup
- Different DATABASE_URL for dev/staging/prod

## Security Considerations (Deferred)

**Current State**: Authentication and JWT validation deferred to future specification

**Preparation for Future Auth**:
- user_id parameter in URL path will be replaced by JWT-extracted user_id
- All endpoints already scoped to user_id (easy to swap source)
- No changes to database schema needed when auth is added
- API contract remains stable (only auth header added)

**Migration Path**:
1. Add JWT middleware to validate tokens
2. Extract user_id from JWT claims
3. Replace URL path user_id with JWT user_id
4. Add 401 responses for missing/invalid tokens
5. No changes to business logic or database queries

## Performance Optimization

### Query Optimization

- Use indexes on user_id and id columns (composite index for common queries)
- Avoid N+1 queries (not applicable for single-table CRUD)
- Use connection pooling to reduce connection overhead

### Response Optimization

- Return only necessary fields (Pydantic models control this)
- Use pagination for large result sets (deferred to future iteration)
- Enable GZIP compression for responses

## Monitoring and Observability

**Logging Strategy**:
- Log all database errors (500 responses)
- Log validation errors (422 responses) for debugging
- Log cross-user access attempts (404 responses) for security audit
- Use structured logging (JSON format) for easy parsing

**Metrics to Track**:
- Request latency per endpoint
- Error rates by status code
- Database connection pool utilization
- Concurrent request count

## References

- FastAPI Documentation: https://fastapi.tiangolo.com/
- SQLModel Documentation: https://sqlmodel.tiangolo.com/
- Neon PostgreSQL: https://neon.tech/docs/
- Pydantic Validation: https://docs.pydantic.dev/latest/
- pytest Documentation: https://docs.pytest.org/
