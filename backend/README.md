# Backend API - Todo Task Management

RESTful API for managing todo tasks with user-scoped data isolation, built with FastAPI and PostgreSQL.

## Features

- **JWT Authentication**: Secure token-based authentication using Better Auth
- **Complete CRUD Operations**: Create, Read, Update, Delete tasks
- **User Isolation**: Each user can only access their own tasks (enforced at database level)
- **Authorization Controls**: 401 for authentication failures, 403 for unauthorized access
- **Input Validation**: Comprehensive validation with detailed error messages
- **Automatic Timestamps**: Created and updated timestamps managed automatically
- **Performance Optimized**: Database indexes for fast queries
- **OpenAPI Documentation**: Interactive API docs at `/docs`
- **Security Logging**: All authentication and authorization events logged

## Tech Stack

- **Framework**: FastAPI 0.109+
- **ORM**: SQLModel 0.0.14+
- **Database**: PostgreSQL (Neon Serverless)
- **Database Driver**: psycopg2-binary 2.9+
- **Validation**: Pydantic 2.5+
- **Authentication**: PyJWT 2.8+ (JWT token verification)
- **Configuration**: python-dotenv 1.0+ (environment variables)
- **Server**: Uvicorn (ASGI server)

## Project Structure

```
backend/
├── src/
│   ├── api/
│   │   ├── main.py              # FastAPI app initialization
│   │   └── routes/
│   │       ├── __init__.py
│   │       └── tasks.py         # Task CRUD endpoints
│   ├── auth/                    # Authentication module
│   │   ├── __init__.py
│   │   ├── jwt_handler.py       # JWT verification logic
│   │   └── dependencies.py      # FastAPI auth dependencies
│   ├── database/
│   │   ├── connection.py        # Database connection & session management
│   │   └── init_db.py          # Database initialization script
│   ├── models/
│   │   └── task.py             # SQLModel Task entity
│   └── schemas/
│       ├── auth.py             # Authentication schemas (AuthUser, TokenPayload)
│       └── task.py             # Pydantic request/response schemas
├── requirements.txt             # Python dependencies
├── .env.example                # Environment variables template
└── test_user_story_1.py        # Verification script
```

## Quick Start

### 1. Prerequisites

- Python 3.11+
- PostgreSQL database (Neon Serverless recommended)
- Virtual environment tool (venv)

### 2. Installation

```bash
# Navigate to project root
cd "/path/to/TODO-HACKATHON/PHASE 2"

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 3. Configuration

Create a `.env` file in the project root:

```bash
# Copy example file
cp backend/.env.example .env

# Edit .env and set your configuration
DATABASE_URL=postgresql://user:password@host:5432/database
BETTER_AUTH_SECRET=your-secret-key-must-match-frontend
ENVIRONMENT=development
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8000
```

**Required Environment Variables:**

- `DATABASE_URL`: PostgreSQL connection string
- `BETTER_AUTH_SECRET`: Shared secret for JWT verification (MUST match frontend Better Auth configuration)

**Neon Serverless PostgreSQL URL format:**
```
postgresql://[user]:[password]@[endpoint].neon.tech/[database]?sslmode=require
```

**CRITICAL**: The `BETTER_AUTH_SECRET` must be identical to the secret used by Better Auth in your Next.js frontend. Token verification will fail if secrets don't match.

### 4. Initialize Database

```bash
# Create database tables
python backend/src/database/init_db.py
```

Expected output:
```
✓ Database engine created with connection pooling
✓ Database tables created successfully
✓ Database connections closed
```

### 5. Start Server

```bash
# Development mode with auto-reload
uvicorn backend.src.api.main:app --reload

# Production mode
uvicorn backend.src.api.main:app --host 0.0.0.0 --port 8000
```

Server will start at: **http://localhost:8000**

### 6. Verify Installation

```bash
# Check health endpoint (no authentication required)
curl http://localhost:8000/health

# Expected response: {"status":"healthy"}
```

## Authentication

### Overview

This API uses **JWT (JSON Web Token)** authentication issued by Better Auth. All task endpoints require a valid JWT token in the Authorization header.

### Authentication Flow

```
1. User logs in via Next.js frontend
   ↓
2. Better Auth issues JWT token
   ↓
3. Frontend includes token in API requests
   ↓
4. Backend verifies token signature and expiration
   ↓
5. Backend extracts user_id from token
   ↓
6. Backend filters all queries by user_id
```

### JWT Token Structure

Tokens issued by Better Auth contain:

```json
{
  "user_id": "unique-user-identifier",
  "email": "user@example.com",
  "exp": 1738368000,
  "iat": 1738364400,
  "sub": "unique-user-identifier"
}
```

### How to Include JWT Token in Requests

All protected endpoints require the `Authorization` header with format:

```
Authorization: Bearer <your-jwt-token>
```

**Example:**

```bash
curl -X GET "http://localhost:8000/api/tasks" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### Authentication vs Authorization

**401 Unauthorized** - Authentication failed:
- Missing Authorization header
- Invalid JWT token (malformed, wrong signature)
- Expired JWT token
- Missing required claims (user_id, email)

**403 Forbidden** - Authorization failed:
- Valid JWT token
- Authenticated user
- Attempting to access another user's resource

### Protected Endpoints

All `/api/tasks` endpoints require authentication:

- `GET /api/tasks` - List user's tasks
- `POST /api/tasks` - Create task
- `GET /api/tasks/{task_id}` - Get specific task
- `PUT /api/tasks/{task_id}` - Update task
- `PATCH /api/tasks/{task_id}/complete` - Toggle completion
- `DELETE /api/tasks/{task_id}` - Delete task

### Public Endpoints

These endpoints do NOT require authentication:

- `GET /health` - Health check
- `GET /docs` - API documentation
- `GET /redoc` - Alternative API documentation
- `GET /openapi.json` - OpenAPI schema

### Token Verification Process

1. **Extract token** from Authorization header
2. **Verify signature** using BETTER_AUTH_SECRET
3. **Check expiration** (reject if expired)
4. **Validate claims** (user_id, email must be present)
5. **Create/update user** in database (automatic on first auth)
6. **Create AuthUser** object with verified identity
7. **Inject into endpoint** via FastAPI dependency

### User Lifecycle Management

**Automatic User Creation**:
- Users are automatically created in the database on first authentication
- No manual user registration required on backend
- Better Auth (frontend) remains the authoritative source for user data
- Backend maintains minimal user references for referential integrity

**User Table**:
```python
users:
  - id (primary key, from JWT)
  - email (indexed)
  - created_at (first authentication)
  - last_seen (most recent authentication)
  - is_active (soft delete flag)
```

**Foreign Key Constraint**:
- `tasks.user_id` → `users.id` (CASCADE on delete)
- Ensures every task belongs to a valid user
- Automatic cleanup: Delete user → all tasks deleted

**User Activity Tracking**:
- `created_at`: Timestamp when user first authenticated
- `last_seen`: Updated on every authentication
- Useful for analytics and user engagement metrics

### Security Features

- **Stateless authentication**: No server-side session storage
- **Signature verification**: Prevents token tampering
- **Expiration enforcement**: Tokens expire automatically
- **User isolation**: Database queries filtered by authenticated user_id
- **Referential integrity**: Foreign key constraints prevent orphaned tasks
- **Cascading deletes**: User deletion automatically removes all tasks
- **Secure logging**: Authentication failures logged without exposing tokens
- **Startup validation**: Server fails to start if BETTER_AUTH_SECRET is missing

## API Endpoints

### Base URL
```
http://localhost:8000/api
```

### Authentication Required

**All task endpoints require JWT authentication.** Include the Authorization header with your JWT token:

```bash
Authorization: Bearer <your-jwt-token>
```

### Endpoints Overview

| Method | Endpoint | Description | Auth Required | Status Codes |
|--------|----------|-------------|---------------|--------------|
| POST | `/api/tasks` | Create a new task | ✅ Yes | 201, 401, 403, 422 |
| GET | `/api/tasks` | List all user tasks | ✅ Yes | 200, 401 |
| GET | `/api/tasks/{id}` | Get single task | ✅ Yes | 200, 401, 403, 404 |
| PUT | `/api/tasks/{id}` | Update task | ✅ Yes | 200, 401, 403, 404, 422 |
| PATCH | `/api/tasks/{id}/complete` | Toggle completion | ✅ Yes | 200, 401, 403, 404, 422 |
| DELETE | `/api/tasks/{id}` | Delete task | ✅ Yes | 204, 401, 403, 404 |
| GET | `/health` | Health check | ❌ No | 200 |

### Example Requests

**Note**: All examples below require a valid JWT token. Replace `<YOUR_JWT_TOKEN>` with your actual token from Better Auth.

#### Create Task
```bash
curl -X POST "http://localhost:8000/api/tasks" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries",
    "description": "Milk, eggs, bread"
  }'
```

Response (201):
```json
{
  "id": 1,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "completed": false,
  "user_id": "user123",
  "created_at": "2026-01-31T10:00:00Z",
  "updated_at": "2026-01-31T10:00:00Z"
}
```

#### List Tasks
```bash
curl "http://localhost:8000/api/tasks" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>"
```

Response (200):
```json
[
  {
    "id": 1,
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "completed": false,
    "user_id": "user123",
    "created_at": "2026-01-31T10:00:00Z",
    "updated_at": "2026-01-31T10:00:00Z"
  }
]
```

#### Get Single Task
```bash
curl "http://localhost:8000/api/tasks/1" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>"
```

#### Update Task
```bash
curl -X PUT "http://localhost:8000/api/tasks/1" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries and milk",
    "description": "Updated shopping list"
  }'
```

#### Toggle Completion
```bash
curl -X PATCH "http://localhost:8000/api/tasks/1/complete" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"completed": true}'
```

#### Delete Task
```bash
curl -X DELETE "http://localhost:8000/api/tasks/1" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>"
```

Response: 204 No Content (empty body)

## API Documentation

Interactive API documentation is available at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## Data Models

### Task Entity

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | integer | Auto | Unique identifier |
| title | string | Yes | Task title (1-500 chars, non-whitespace) |
| description | string | No | Task description (max 2000 chars) |
| completed | boolean | Auto | Completion status (default: false) |
| user_id | string | Yes | Owner identifier (from URL path) |
| created_at | datetime | Auto | Creation timestamp (UTC) |
| updated_at | datetime | Auto | Last modification timestamp (UTC) |

### Validation Rules

**Title:**
- Required field
- 1-500 characters
- Must contain at least one non-whitespace character
- Leading/trailing whitespace automatically trimmed

**Description:**
- Optional field
- Maximum 2000 characters

## Security

### User Isolation

All endpoints enforce user isolation at the database query level:

- Queries filter by `user_id` from URL path parameter
- Cross-user access attempts return 404 (not 403)
- No information leakage about task existence for other users

**Example:**
```bash
# User A tries to access User B's task
curl "http://localhost:8000/api/userA/tasks/999"
# Returns 404 even if task 999 exists for userB
```

### Input Validation

- All inputs validated via Pydantic schemas
- Validation errors return 422 with detailed field-level messages
- SQL injection prevented by SQLModel ORM
- No raw SQL queries used

## Performance

### Database Indexes

Optimized for common query patterns:

- **Single column index**: `user_id` (for listing tasks)
- **Composite index**: `(user_id, id)` (for single task lookups)

### Connection Pooling

Configured for Neon Serverless PostgreSQL:

- Pool size: 5 connections
- Max overflow: 10 connections
- Pool pre-ping: Enabled (verifies connections before use)
- Pool recycle: 3600 seconds (1 hour)

### Expected Performance

- Single task operations: <50ms
- List operations: <100ms (for typical user task counts)
- Concurrent requests: Supports 100+ concurrent users

## Logging

All API operations are logged with structured information:

**Info Level:**
- Task creation, updates, deletions
- Successful retrievals
- Operation counts (e.g., "Retrieved 5 tasks")

**Warning Level:**
- 404 errors (task not found or access denied)
- Cross-user access attempts
- Validation failures

**Error Level:**
- Database errors
- Unexpected exceptions

**Log Format:**
```
2026-01-31 10:00:00 - backend.src.api.routes.tasks - INFO - Task created successfully: task_id=1, user_id=user123
2026-01-31 10:01:00 - backend.src.api.routes.tasks - WARNING - Task not found or access denied: task_id=999, user_id=user123
```

## Testing

### Automated Verification

Run the verification script to test all endpoints:

```bash
# Ensure server is running first
python backend/test_user_story_1.py
```

Tests include:
- Create task validation
- List tasks validation
- Get single task validation
- User isolation verification
- Input validation error testing

### Manual Testing

Use the interactive Swagger UI at http://localhost:8000/docs to:
- Test all endpoints interactively
- View request/response schemas
- See example payloads
- Test error scenarios

## Error Handling

### Error Response Format

All errors return a consistent JSON format:

```json
{
  "detail": "Error message here"
}
```

### Status Codes

| Code | Meaning | When |
|------|---------|------|
| 200 | OK | Successful GET, PUT, PATCH |
| 201 | Created | Successful POST |
| 204 | No Content | Successful DELETE |
| 401 | Unauthorized | Authentication failed (missing/invalid/expired token) |
| 403 | Forbidden | Authorization failed (valid token, wrong user) |
| 404 | Not Found | Task doesn't exist |
| 422 | Unprocessable Entity | Validation error |
| 500 | Internal Server Error | Server error |

### Validation Error Format

422 errors include field-level details:

```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "String should have at least 1 character",
      "type": "string_too_short"
    }
  ]
}
```

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest httpx

# Run tests (when implemented)
pytest backend/tests/
```

### Code Style

- Follow PEP 8 guidelines
- Use type hints throughout
- Add docstrings to all functions
- Keep functions focused (single responsibility)

### Adding New Endpoints

1. Define Pydantic schemas in `backend/src/schemas/`
2. Add endpoint function to `backend/src/api/routes/tasks.py`
3. Use dependency injection for database sessions
4. Add comprehensive docstrings
5. Include logging statements
6. Update this README

## Troubleshooting

### Authentication Errors

#### Error: 401 "Authentication required"

**Cause**: No Authorization header provided

**Solution**:
```bash
# Add Authorization header with Bearer token
curl -X GET "http://localhost:8000/api/tasks" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>"
```

---

#### Error: 401 "Invalid token"

**Cause**: Token is malformed or has invalid signature

**Solutions**:
1. Verify token format is correct (should be three base64url-encoded parts separated by dots)
2. Ensure BETTER_AUTH_SECRET matches between frontend and backend
3. Check that token was issued by Better Auth (not manually created)
4. Verify token hasn't been tampered with

```bash
# Check BETTER_AUTH_SECRET in backend/.env
cat .env | grep BETTER_AUTH_SECRET

# Verify it matches frontend Better Auth configuration
```

---

#### Error: 401 "Token expired"

**Cause**: JWT token has passed its expiration time

**Solution**: Obtain a new token by logging in again through the frontend

**Prevention**: Implement token refresh mechanism in frontend (future enhancement)

---

#### Error: 401 "Invalid token claims"

**Cause**: Token is missing required claims (user_id, email, or exp)

**Solution**: Ensure Better Auth is configured to include these claims in JWT tokens

**Better Auth Configuration** (frontend):
```typescript
// Ensure JWT plugin includes required claims
export const authConfig = {
  plugins: [
    jwt({
      claims: {
        user_id: true,  // Required
        email: true,    // Required
        exp: true       // Required
      }
    })
  ]
}
```

---

#### Error: 403 "Access denied"

**Cause**: Valid authentication but attempting to access another user's resource

**Solution**: This is expected behavior for security. Users can only access their own tasks.

**Example**:
```bash
# User A tries to access User B's task
# This will return 403 Forbidden (not 404)
curl -X GET "http://localhost:8000/api/tasks/999" \
  -H "Authorization: Bearer <USER_A_TOKEN>"
```

---

#### Error: "BETTER_AUTH_SECRET environment variable not set"

**Cause**: Server started without BETTER_AUTH_SECRET configured

**Solution**:
1. Create `.env` file in project root
2. Add BETTER_AUTH_SECRET with the same value as frontend
3. Restart server

```bash
# Add to .env file
echo "BETTER_AUTH_SECRET=your-secret-key-here" >> .env

# Restart server
uvicorn backend.src.api.main:app --reload
```

---

#### Error: "BETTER_AUTH_SECRET mismatch"

**Symptoms**: Valid tokens from frontend return "Invalid token" error

**Cause**: Backend and frontend are using different secrets

**Solution**:
1. Verify frontend Better Auth secret
2. Copy exact same value to backend .env
3. Restart backend server

**Important**: Secrets are case-sensitive and must match exactly (including any special characters)

---

### Database Connection Errors

**Error**: `ValueError: DATABASE_URL environment variable is not set`

**Solution**: Create `.env` file with valid `DATABASE_URL`

---

**Error**: `Connection refused` or `timeout`

**Solution**:
- Verify database is accessible
- Check firewall rules
- Verify connection string format
- For Neon: Ensure `?sslmode=require` is included

### Import Errors

**Error**: `ModuleNotFoundError: No module named 'fastapi'`

**Solution**: Install dependencies: `pip install -r backend/requirements.txt`

### Server Won't Start

**Error**: `Address already in use`

**Solution**:
- Kill existing process: `lsof -ti:8000 | xargs kill -9`
- Or use different port: `uvicorn backend.src.api.main:app --port 8001`

### Validation Errors

**Error**: 422 with "Title cannot be only whitespace"

**Solution**: Ensure title contains at least one non-whitespace character

---

### Common Authentication Issues

| Symptom | Likely Cause | Solution |
|---------|--------------|----------|
| All requests return 401 | BETTER_AUTH_SECRET mismatch | Verify secrets match between frontend/backend |
| Token works initially, then fails | Token expired | Obtain new token by logging in again |
| 403 when accessing own tasks | user_id mismatch in database | Verify owner_id in tasks table matches JWT user_id |
| Server won't start | Missing BETTER_AUTH_SECRET | Add to .env file |
| "Invalid token" with valid token | Wrong secret or tampered token | Check BETTER_AUTH_SECRET, get fresh token |

---

### Debugging Tips

**Enable Debug Logging**:
```bash
# Set LOG_LEVEL=DEBUG in .env
LOG_LEVEL=DEBUG

# Restart server to see detailed authentication logs
uvicorn backend.src.api.main:app --reload
```

**Check Authentication Logs**:
```bash
# Authentication failures are logged with WARNING level
# Look for lines like:
# "Authentication failed: Token expired"
# "Authorization failed - GET task: task_id=123, user_id=user456"
```

**Verify JWT Token Contents** (for debugging only):
```bash
# Decode JWT token (without verification) to inspect claims
# Use https://jwt.io or:
echo "<YOUR_JWT_TOKEN>" | cut -d. -f2 | base64 -d | jq
```

**Test with curl**:
```bash
# Test authentication with verbose output
curl -v -X GET "http://localhost:8000/api/tasks" \
  -H "Authorization: Bearer <YOUR_JWT_TOKEN>"

# Check response headers for WWW-Authenticate on 401 errors
```

## Production Deployment

### Environment Variables

Set these in production:

```bash
DATABASE_URL=postgresql://...  # Production database URL
ENVIRONMENT=production
LOG_LEVEL=WARNING
HOST=0.0.0.0
PORT=8000
```

### Security Checklist

- [ ] Use HTTPS (TLS/SSL)
- [ ] Set restrictive CORS origins (not `*`)
- [ ] Use environment variables for secrets
- [ ] Enable rate limiting
- [ ] Set up monitoring and alerting
- [ ] Configure log aggregation
- [ ] Use connection pooling
- [ ] Set up database backups

### Recommended Deployment

- **Platform**: Railway, Render, or AWS ECS
- **Database**: Neon Serverless PostgreSQL
- **Server**: Uvicorn with Gunicorn (multiple workers)
- **Monitoring**: Sentry for error tracking
- **Logging**: CloudWatch or Datadog

## Support

For issues or questions:

1. Check this README
2. Review API documentation at `/docs`
3. Check application logs
4. Review the specification in `specs/001-backend-api-database/`

## License

[Your License Here]

## Contributors

- Backend API & Database Team
- Built with Claude Code (Spec-Driven Development)
