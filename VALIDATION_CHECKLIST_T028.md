# Validation Checklist (T028)

## Purpose
Verify that all implemented endpoints work correctly, user isolation is enforced, and validation is functioning as expected.

## Prerequisites

1. **Database Setup**:
   ```bash
   # Ensure DATABASE_URL is configured in .env
   cat .env | grep DATABASE_URL

   # Initialize database tables
   python backend/src/database/init_db.py
   ```

2. **Start Server**:
   ```bash
   # Terminal 1: Start FastAPI server
   cd "/mnt/c/Users/mrama/OneDrive/Desktop/TODO-HACKATHON/PHASE 2"
   source venv/bin/activate
   uvicorn backend.src.api.main:app --reload
   ```

3. **Verify Server is Running**:
   ```bash
   # Terminal 2: Check health endpoint
   curl http://localhost:8000/health
   # Expected: {"status":"healthy"}
   ```

---

## Validation Checklist

### 1. Health Check ✓
- [ ] Server responds to health endpoint
- [ ] Returns `{"status":"healthy"}`
- [ ] Response time < 100ms

**Test Command**:
```bash
curl http://localhost:8000/health
```

---

### 2. API Documentation ✓
- [ ] Swagger UI accessible at http://localhost:8000/docs
- [ ] ReDoc accessible at http://localhost:8000/redoc
- [ ] OpenAPI schema at http://localhost:8000/openapi.json
- [ ] All 6 endpoints visible in documentation
- [ ] Request/response schemas displayed correctly

**Manual Test**: Open browser and navigate to each URL

---

### 3. Create Task (POST) ✓

#### Test 3.1: Valid Task with Description
- [ ] Returns 201 Created
- [ ] Response includes all fields (id, title, description, completed, user_id, created_at, updated_at)
- [ ] `completed` defaults to `false`
- [ ] `user_id` matches path parameter
- [ ] Timestamps are in ISO 8601 format

**Test Command**:
```bash
curl -X POST "http://localhost:8000/api/user123/tasks" \
  -H "Content-Type: application/json" \
  -d '{"title": "Buy groceries", "description": "Milk, eggs, bread"}' \
  -w "\nStatus: %{http_code}\n"
```

**Expected Response** (201):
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

#### Test 3.2: Valid Task without Description
- [ ] Returns 201 Created
- [ ] `description` is `null`

**Test Command**:
```bash
curl -X POST "http://localhost:8000/api/user123/tasks" \
  -H "Content-Type: application/json" \
  -d '{"title": "Call dentist"}' \
  -w "\nStatus: %{http_code}\n"
```

#### Test 3.3: Invalid - Empty Title
- [ ] Returns 422 Unprocessable Entity
- [ ] Error message indicates title validation failure

**Test Command**:
```bash
curl -X POST "http://localhost:8000/api/user123/tasks" \
  -H "Content-Type: application/json" \
  -d '{"title": ""}' \
  -w "\nStatus: %{http_code}\n"
```

**Expected Response** (422):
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

#### Test 3.4: Invalid - Whitespace-Only Title
- [ ] Returns 422 Unprocessable Entity
- [ ] Error message: "Title cannot be only whitespace"

**Test Command**:
```bash
curl -X POST "http://localhost:8000/api/user123/tasks" \
  -H "Content-Type: application/json" \
  -d '{"title": "   "}' \
  -w "\nStatus: %{http_code}\n"
```

#### Test 3.5: Invalid - Missing Title
- [ ] Returns 422 Unprocessable Entity
- [ ] Error message indicates required field missing

**Test Command**:
```bash
curl -X POST "http://localhost:8000/api/user123/tasks" \
  -H "Content-Type: application/json" \
  -d '{"description": "Test"}' \
  -w "\nStatus: %{http_code}\n"
```

---

### 4. List Tasks (GET) ✓

#### Test 4.1: List Tasks for User with Tasks
- [ ] Returns 200 OK
- [ ] Response is an array
- [ ] Contains previously created tasks
- [ ] Tasks ordered by `created_at` (oldest first)
- [ ] All tasks have `user_id` matching path parameter

**Test Command**:
```bash
curl "http://localhost:8000/api/user123/tasks" \
  -w "\nStatus: %{http_code}\n"
```

#### Test 4.2: List Tasks for User with No Tasks
- [ ] Returns 200 OK
- [ ] Response is empty array `[]`

**Test Command**:
```bash
curl "http://localhost:8000/api/newuser456/tasks" \
  -w "\nStatus: %{http_code}\n"
```

**Expected Response** (200):
```json
[]
```

---

### 5. Get Single Task (GET) ✓

#### Test 5.1: Get Existing Task (Same User)
- [ ] Returns 200 OK
- [ ] Response contains correct task
- [ ] All fields present and correct

**Test Command** (replace `1` with actual task ID):
```bash
curl "http://localhost:8000/api/user123/tasks/1" \
  -w "\nStatus: %{http_code}\n"
```

#### Test 5.2: Get Non-Existent Task
- [ ] Returns 404 Not Found
- [ ] Error message: "Task not found"

**Test Command**:
```bash
curl "http://localhost:8000/api/user123/tasks/99999" \
  -w "\nStatus: %{http_code}\n"
```

**Expected Response** (404):
```json
{
  "detail": "Task not found"
}
```

#### Test 5.3: User Isolation - Cross-User Access
- [ ] Returns 404 Not Found (not 403)
- [ ] Error message: "Task not found"
- [ ] Does NOT reveal that task exists for another user

**Test Command** (use task ID from user123, but access as different user):
```bash
# First, create task as user123 and note the ID
curl -X POST "http://localhost:8000/api/user123/tasks" \
  -H "Content-Type: application/json" \
  -d '{"title": "User123 task"}'

# Then try to access as different user (should return 404)
curl "http://localhost:8000/api/differentuser/tasks/1" \
  -w "\nStatus: %{http_code}\n"
```

**Expected Response** (404):
```json
{
  "detail": "Task not found"
}
```

---

### 6. Update Task (PUT) ✓

#### Test 6.1: Update Title and Description
- [ ] Returns 200 OK
- [ ] Response shows updated fields
- [ ] `updated_at` timestamp is newer than `created_at`
- [ ] `created_at` remains unchanged

**Test Command** (replace `1` with actual task ID):
```bash
curl -X PUT "http://localhost:8000/api/user123/tasks/1" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated title", "description": "Updated description"}' \
  -w "\nStatus: %{http_code}\n"
```

#### Test 6.2: Update Title Only (Partial Update)
- [ ] Returns 200 OK
- [ ] Title updated
- [ ] Description unchanged

**Test Command**:
```bash
curl -X PUT "http://localhost:8000/api/user123/tasks/1" \
  -H "Content-Type: application/json" \
  -d '{"title": "New title only"}' \
  -w "\nStatus: %{http_code}\n"
```

#### Test 6.3: Update Non-Existent Task
- [ ] Returns 404 Not Found

**Test Command**:
```bash
curl -X PUT "http://localhost:8000/api/user123/tasks/99999" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated"}' \
  -w "\nStatus: %{http_code}\n"
```

#### Test 6.4: User Isolation - Update Another User's Task
- [ ] Returns 404 Not Found (not 403)

**Test Command**:
```bash
curl -X PUT "http://localhost:8000/api/differentuser/tasks/1" \
  -H "Content-Type: application/json" \
  -d '{"title": "Hacked"}' \
  -w "\nStatus: %{http_code}\n"
```

---

### 7. Toggle Completion (PATCH) ✓

#### Test 7.1: Mark Task as Complete
- [ ] Returns 200 OK
- [ ] `completed` is `true`
- [ ] `updated_at` timestamp updated

**Test Command**:
```bash
curl -X PATCH "http://localhost:8000/api/user123/tasks/1/complete" \
  -H "Content-Type: application/json" \
  -d '{"completed": true}' \
  -w "\nStatus: %{http_code}\n"
```

#### Test 7.2: Mark Task as Incomplete
- [ ] Returns 200 OK
- [ ] `completed` is `false`

**Test Command**:
```bash
curl -X PATCH "http://localhost:8000/api/user123/tasks/1/complete" \
  -H "Content-Type: application/json" \
  -d '{"completed": false}' \
  -w "\nStatus: %{http_code}\n"
```

#### Test 7.3: Toggle Non-Existent Task
- [ ] Returns 404 Not Found

**Test Command**:
```bash
curl -X PATCH "http://localhost:8000/api/user123/tasks/99999/complete" \
  -H "Content-Type: application/json" \
  -d '{"completed": true}' \
  -w "\nStatus: %{http_code}\n"
```

#### Test 7.4: User Isolation - Toggle Another User's Task
- [ ] Returns 404 Not Found (not 403)

**Test Command**:
```bash
curl -X PATCH "http://localhost:8000/api/differentuser/tasks/1/complete" \
  -H "Content-Type: application/json" \
  -d '{"completed": true}' \
  -w "\nStatus: %{http_code}\n"
```

---

### 8. Delete Task (DELETE) ✓

#### Test 8.1: Delete Existing Task
- [ ] Returns 204 No Content
- [ ] Response body is empty
- [ ] Task no longer appears in list
- [ ] Subsequent GET returns 404

**Test Commands**:
```bash
# Delete task
curl -X DELETE "http://localhost:8000/api/user123/tasks/1" \
  -w "\nStatus: %{http_code}\n"

# Verify deletion - should return 404
curl "http://localhost:8000/api/user123/tasks/1" \
  -w "\nStatus: %{http_code}\n"
```

#### Test 8.2: Delete Non-Existent Task
- [ ] Returns 404 Not Found

**Test Command**:
```bash
curl -X DELETE "http://localhost:8000/api/user123/tasks/99999" \
  -w "\nStatus: %{http_code}\n"
```

#### Test 8.3: User Isolation - Delete Another User's Task
- [ ] Returns 404 Not Found (not 403)
- [ ] Task remains in database for actual owner

**Test Command**:
```bash
curl -X DELETE "http://localhost:8000/api/differentuser/tasks/2" \
  -w "\nStatus: %{http_code}\n"
```

---

### 9. Automated Verification Script ✓

- [ ] Run verification script successfully
- [ ] All tests pass

**Test Command**:
```bash
python backend/test_user_story_1.py
```

**Expected Output**:
```
============================================================
USER STORY 1 VERIFICATION: Create and View Tasks
============================================================

✓ Server is running

============================================================
TEST: Create Task (POST)
============================================================
Status Code: 201
✓ PASS: Task has ID
✓ PASS: Title matches
✓ PASS: Description matches
✓ PASS: Task is not completed
✓ PASS: User ID matches
✓ PASS: Has created_at timestamp
✓ PASS: Has updated_at timestamp

[... more tests ...]

============================================================
VERIFICATION COMPLETE
============================================================
```

---

### 10. Logging Verification ✓

- [ ] Server logs show INFO messages for successful operations
- [ ] Server logs show WARNING messages for 404 errors
- [ ] Logs include user_id and task_id context

**Check Server Logs** (Terminal 1 where server is running):
```
INFO:     backend.src.api.routes.tasks:Creating task for user_id=user123, title='Buy groceries'
INFO:     backend.src.api.routes.tasks:Task created successfully: task_id=1, user_id=user123
INFO:     backend.src.api.routes.tasks:Listing tasks for user_id=user123
INFO:     backend.src.api.routes.tasks:Retrieved 1 tasks for user_id=user123
WARNING:  backend.src.api.routes.tasks:Task not found or access denied: task_id=99999, user_id=user123
```

---

## Summary Checklist

### Core Functionality
- [ ] All 6 endpoints work correctly
- [ ] Status codes are correct (200, 201, 204, 404, 422)
- [ ] Request/response formats match OpenAPI spec
- [ ] Timestamps are generated and updated automatically

### User Isolation
- [ ] Users can only access their own tasks
- [ ] Cross-user access returns 404 (not 403)
- [ ] No information leakage about other users' tasks

### Validation
- [ ] Empty title rejected (422)
- [ ] Whitespace-only title rejected (422)
- [ ] Missing required fields rejected (422)
- [ ] Valid inputs accepted

### Error Handling
- [ ] Consistent error format (`{"detail": ...}`)
- [ ] Appropriate status codes
- [ ] Clear error messages

### Performance
- [ ] Response times < 100ms for single operations
- [ ] No errors or warnings in logs (except expected 404s)

### Documentation
- [ ] Swagger UI works and shows all endpoints
- [ ] OpenAPI schema is valid
- [ ] Examples in docs are accurate

---

## Completion Criteria

**T028 is complete when:**
- All checklist items are marked ✓
- No unexpected errors in server logs
- All automated tests pass
- Manual testing confirms user isolation
- Validation errors work as expected

**Mark as complete in tasks.md:**
```markdown
- [x] T028 Run quickstart.md validation checklist (verify all endpoints work, user isolation enforced, validation working)
```

---

## Troubleshooting

### Issue: Server won't start
**Solution**: Check DATABASE_URL in .env, ensure database is accessible

### Issue: 500 errors
**Solution**: Check server logs for stack traces, verify database connection

### Issue: Tests fail
**Solution**: Ensure database is initialized, check for existing data conflicts

### Issue: Cross-user access doesn't return 404
**Solution**: Verify user_id filtering in queries, check composite index

---

**Validation Date**: _____________
**Validated By**: _____________
**Result**: ☐ PASS  ☐ FAIL
**Notes**: _____________
