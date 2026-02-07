# Quickstart Guide: Backend API & Database

**Feature**: Backend API & Database (001-backend-api-database)
**Date**: 2026-01-31
**Purpose**: Setup instructions and testing guide for the backend API

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Access to Neon Serverless PostgreSQL database
- Git (for version control)

## Environment Setup

### 1. Clone Repository and Navigate to Backend

```bash
cd backend/
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Required dependencies** (requirements.txt):
```
fastapi==0.109.0
sqlmodel==0.0.14
psycopg2-binary==2.9.9
pydantic==2.5.3
uvicorn[standard]==0.27.0
python-dotenv==1.0.0
pytest==7.4.4
httpx==0.26.0
```

### 4. Configure Environment Variables

Create a `.env` file in the backend directory:

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your database credentials
```

**.env file contents**:
```bash
# Database Configuration
DATABASE_URL=postgresql://user:password@ep-example-123456.us-east-2.aws.neon.tech/neondb

# Application Configuration
ENVIRONMENT=development
LOG_LEVEL=INFO

# Server Configuration
HOST=0.0.0.0
PORT=8000
```

**Getting Neon Database URL**:
1. Sign up at https://neon.tech
2. Create a new project
3. Copy the connection string from the dashboard
4. Replace the DATABASE_URL value in .env

### 5. Initialize Database Schema

```bash
# Run database migrations (creates tables)
python -m src.database.init_db
```

This will create the `tasks` table with all required fields and indexes.

## Running the Application

### Development Server

```bash
# Start FastAPI development server with auto-reload
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API Base URL**: http://localhost:8000
- **Interactive API Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative API Docs**: http://localhost:8000/redoc (ReDoc)

### Production Server

```bash
# Start production server with multiple workers
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Testing

### Using Interactive Docs (Recommended for Manual Testing)

1. Open http://localhost:8000/docs in your browser
2. Expand any endpoint (e.g., POST /api/{user_id}/tasks)
3. Click "Try it out"
4. Fill in parameters and request body
5. Click "Execute"
6. View response

### Using cURL

**Create a task**:
```bash
curl -X POST "http://localhost:8000/api/user123/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries",
    "description": "Milk, eggs, bread"
  }'
```

**List all tasks for a user**:
```bash
curl -X GET "http://localhost:8000/api/user123/tasks"
```

**Get a specific task**:
```bash
curl -X GET "http://localhost:8000/api/user123/tasks/1"
```

**Update a task**:
```bash
curl -X PUT "http://localhost:8000/api/user123/tasks/1" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries and milk",
    "description": "Updated shopping list"
  }'
```

**Toggle task completion**:
```bash
curl -X PATCH "http://localhost:8000/api/user123/tasks/1/complete" \
  -H "Content-Type: application/json" \
  -d '{
    "completed": true
  }'
```

**Delete a task**:
```bash
curl -X DELETE "http://localhost:8000/api/user123/tasks/1"
```

### Using Python httpx

```python
import httpx

# Create a task
response = httpx.post(
    "http://localhost:8000/api/user123/tasks",
    json={"title": "Buy groceries", "description": "Milk, eggs, bread"}
)
print(response.status_code)  # 201
print(response.json())

# List all tasks
response = httpx.get("http://localhost:8000/api/user123/tasks")
print(response.json())

# Get specific task
response = httpx.get("http://localhost:8000/api/user123/tasks/1")
print(response.json())

# Update task
response = httpx.put(
    "http://localhost:8000/api/user123/tasks/1",
    json={"title": "Buy groceries and milk"}
)
print(response.json())

# Toggle completion
response = httpx.patch(
    "http://localhost:8000/api/user123/tasks/1/complete",
    json={"completed": True}
)
print(response.json())

# Delete task
response = httpx.delete("http://localhost:8000/api/user123/tasks/1")
print(response.status_code)  # 204
```

## Running Tests

### Run All Tests

```bash
# Run all tests with coverage
pytest tests/ -v --cov=src --cov-report=html
```

### Run Specific Test Suites

```bash
# Contract tests only
pytest tests/contract/ -v

# Integration tests only
pytest tests/integration/ -v

# Unit tests only
pytest tests/unit/ -v
```

### Test Coverage Report

After running tests with coverage, open `htmlcov/index.html` in your browser to view detailed coverage report.

## Verification Checklist

Use this checklist to verify the backend is working correctly:

- [ ] **Database Connection**: Server starts without connection errors
- [ ] **Create Task**: POST /api/{user_id}/tasks returns 201 with task object
- [ ] **List Tasks**: GET /api/{user_id}/tasks returns 200 with array
- [ ] **Get Task**: GET /api/{user_id}/tasks/{id} returns 200 with task object
- [ ] **Update Task**: PUT /api/{user_id}/tasks/{id} returns 200 with updated task
- [ ] **Toggle Completion**: PATCH /api/{user_id}/tasks/{id}/complete returns 200
- [ ] **Delete Task**: DELETE /api/{user_id}/tasks/{id} returns 204
- [ ] **User Isolation**: User A cannot access User B's tasks (404)
- [ ] **Validation**: Empty title returns 422 error
- [ ] **Not Found**: Non-existent task returns 404 error
- [ ] **Interactive Docs**: http://localhost:8000/docs loads successfully

## Common Issues and Solutions

### Issue: Database Connection Error

**Error**: `could not connect to server: Connection refused`

**Solution**:
1. Verify DATABASE_URL in .env is correct
2. Check Neon dashboard for database status
3. Ensure your IP is allowed (Neon allows all IPs by default)
4. Test connection: `psql $DATABASE_URL`

### Issue: Module Not Found Error

**Error**: `ModuleNotFoundError: No module named 'fastapi'`

**Solution**:
1. Ensure virtual environment is activated
2. Reinstall dependencies: `pip install -r requirements.txt`
3. Verify Python version: `python --version` (should be 3.11+)

### Issue: Port Already in Use

**Error**: `[Errno 48] Address already in use`

**Solution**:
1. Find process using port 8000: `lsof -i :8000`
2. Kill the process: `kill -9 <PID>`
3. Or use a different port: `uvicorn src.api.main:app --port 8001`

### Issue: Validation Error on Task Creation

**Error**: `422 Unprocessable Entity`

**Solution**:
1. Check request body matches TaskCreate schema
2. Ensure title is not empty or whitespace-only
3. Verify title length is 1-500 characters
4. Verify description length is max 2000 characters (if provided)

### Issue: 404 for Existing Task

**Error**: Task exists but returns 404

**Solution**:
1. Verify user_id in URL matches task owner
2. Check task_id is correct
3. User isolation prevents cross-user access (this is expected behavior)

## Development Workflow

### Making Changes

1. **Modify code** in `src/` directory
2. **Server auto-reloads** (if using --reload flag)
3. **Test changes** via interactive docs or cURL
4. **Run tests** to verify no regressions
5. **Commit changes** with descriptive message

### Adding New Endpoints

1. Define route in `src/api/routes/tasks.py`
2. Add request/response schemas in `src/schemas/task.py`
3. Update OpenAPI spec in `specs/001-backend-api-database/contracts/tasks-api.yaml`
4. Write tests in `tests/contract/` and `tests/integration/`
5. Update this quickstart guide if needed

### Database Schema Changes

1. Create Alembic migration: `alembic revision --autogenerate -m "description"`
2. Review generated migration in `alembic/versions/`
3. Apply migration: `alembic upgrade head`
4. Update `data-model.md` documentation
5. Update SQLModel definitions in `src/models/task.py`

## Performance Testing

### Load Testing with Apache Bench

```bash
# Test create endpoint (100 requests, 10 concurrent)
ab -n 100 -c 10 -p task.json -T application/json \
  http://localhost:8000/api/user123/tasks

# Test list endpoint (1000 requests, 50 concurrent)
ab -n 1000 -c 50 http://localhost:8000/api/user123/tasks
```

**task.json**:
```json
{"title": "Load test task", "description": "Testing performance"}
```

### Expected Performance

- **Create Task**: <100ms average response time
- **List Tasks**: <50ms average response time (for <100 tasks)
- **Get Task**: <50ms average response time
- **Update Task**: <100ms average response time
- **Delete Task**: <50ms average response time
- **Concurrent Requests**: 100+ requests/second without errors

## Next Steps

After verifying the backend is working:

1. **Review API Contracts**: Check `contracts/tasks-api.yaml` for complete API specification
2. **Run Full Test Suite**: Ensure all tests pass before proceeding
3. **Proceed to Tasks**: Run `/sp.tasks` to generate implementation task list
4. **Implement via Agents**: Use fastapi-backend-dev and neon-db-expert agents for implementation

## Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **SQLModel Documentation**: https://sqlmodel.tiangolo.com/
- **Neon PostgreSQL Docs**: https://neon.tech/docs/
- **OpenAPI Specification**: `contracts/tasks-api.yaml`
- **Data Model**: `data-model.md`
- **Research Notes**: `research.md`

## Support

For issues or questions:
1. Check this quickstart guide
2. Review error messages in server logs
3. Consult research.md for implementation patterns
4. Check OpenAPI spec for correct request/response formats
