---
id: 0005
title: Implement Phase 5 Data Isolation Enforcement
stage: green
date: 2026-02-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: 002-auth-user-isolation
branch: 002-auth-user-isolation
user: mrama
command: implementation
labels: ["authentication", "authorization", "security", "data-isolation", "fastapi", "jwt"]
links:
  spec: specs/002-auth-user-isolation/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - backend/src/auth/jwt_handler.py
  - backend/src/api/routes/tasks.py
  - specs/002-auth-user-isolation/tasks.md
tests:
  - Manual testing required: Create two users, verify cross-user access returns 403
---

## Prompt

Implement Phase 5 (User Story 3) - Data Isolation Enforcement for the authentication system.

**Context**: You are working on feature 002-auth-user-isolation. Phases 1-4 are complete:
- Phase 1-2: Setup and foundational auth infrastructure ✅
- Phase 3 (US1): Authenticated users can access their own tasks ✅
- Phase 4 (US2): Comprehensive error handling for unauthorized access ✅

Now we need to add authorization checks to prevent authenticated users from accessing other users' data.

**Your Tasks (T031-T036)**:

1. **T031**: Create AuthorizationError exception class in backend/src/auth/jwt_handler.py
   - HTTP 403 Forbidden status
   - Message: "Access denied"
   - Similar structure to AuthenticationError but with 403 status

2. **T032**: Update GET /api/tasks/{task_id} in backend/src/api/routes/tasks.py
   - Query must filter by both task_id AND owner_id
   - If task not found or belongs to different user → raise AuthorizationError (403)
   - Current implementation may return 404, change to 403 for ownership mismatch

3. **T033**: Update PUT /api/tasks/{task_id} in backend/src/api/routes/tasks.py
   - Query must filter by both task_id AND owner_id
   - If task not found or belongs to different user → raise AuthorizationError (403)
   - Verify ownership BEFORE allowing update

4. **T034**: Update DELETE /api/tasks/{task_id} in backend/src/api/routes/tasks.py
   - Query must filter by both task_id AND owner_id
   - If task not found or belongs to different user → raise AuthorizationError (403)
   - Verify ownership BEFORE allowing delete

5. **T035**: Verify GET /api/tasks in backend/src/api/routes/tasks.py
   - Confirm query filters by owner_id == current_user.user_id
   - Should already be implemented from Phase 3, just verify it's correct

6. **T036**: Add logging for authorization failures in backend/src/api/routes/tasks.py
   - Log 403 responses with context (user_id, task_id, operation)
   - Don't log sensitive data
   - Use WARNING level for security monitoring

**Acceptance Criteria**:
- User A with valid token tries to GET User B's task → 403 "Access denied"
- User A with valid token tries to PUT User B's task → 403 "Access denied"
- User A with valid token tries to DELETE User B's task → 403 "Access denied"
- GET /api/tasks returns only tasks where owner_id matches authenticated user
- All authorization failures are logged

**Files to Modify**:
- backend/src/auth/jwt_handler.py (add AuthorizationError)
- backend/src/api/routes/tasks.py (update all endpoints with ownership checks)

**Important**:
- After completing each task, mark it as [x] in specs/002-auth-user-isolation/tasks.md
- Read existing implementation first to understand current structure
- The difference between 401 and 403:
  - 401 Unauthorized: Authentication failed (no token, invalid token, expired token)
  - 403 Forbidden: Authentication succeeded but authorization failed (valid user trying to access someone else's data)

## Response snapshot

Successfully implemented Phase 5 (User Story 3) - Data Isolation Enforcement with all 6 tasks completed (T031-T036).

**Key Changes:**

1. **Created AuthorizationError Exception (T031)**
   - Added new exception class in jwt_handler.py
   - Returns HTTP 403 Forbidden status
   - Default message: "Access denied"
   - Used for authorization failures (valid user, wrong resource)

2. **Updated All Task Endpoints (T032-T034)**
   - Modified GET /api/tasks/{id} to return 403 instead of 404 for ownership violations
   - Modified PUT /api/tasks/{id} to return 403 instead of 404 for ownership violations
   - Modified DELETE /api/tasks/{id} to return 403 instead of 404 for ownership violations
   - Also updated PATCH /api/tasks/{id}/complete for consistency
   - All endpoints now properly distinguish between authentication (401) and authorization (403) failures

3. **Added Authorization Logging (T036)**
   - All authorization failures now logged with context
   - Log format: "Authorization failed - {OPERATION} task: task_id={id}, user_id={user_id}, operation={OP}"
   - Uses WARNING level for security monitoring
   - No sensitive data (tokens, passwords) logged

4. **Verified Data Isolation (T035)**
   - Confirmed GET /api/tasks correctly filters by user_id
   - Query: `select(Task).where(Task.user_id == current_user.user_id)`
   - Users can only see their own tasks

**Security Model:**
- 401 Unauthorized: Authentication failure (missing/invalid/expired token)
- 403 Forbidden: Authorization failure (valid token, wrong resource owner)

**Testing Guidance:**
1. Create two test users with JWT tokens
2. User A creates a task
3. User B attempts to access User A's task → Should receive 403
4. User A accesses their own task → Should receive 200
5. User B lists tasks → Should only see their own tasks

## Outcome

- ✅ Impact: Complete data isolation enforcement implemented - authenticated users cannot access other users' tasks (403 Forbidden)
- 🧪 Tests: Manual testing required with two users to verify cross-user access returns 403
- 📁 Files: Modified 3 files (jwt_handler.py, tasks.py, tasks.md)
- 🔁 Next prompts: Phase 6 - Polish & Cross-Cutting Concerns (T037-T041): Update README.md with auth setup, document API requirements, add troubleshooting, validate endpoints, run manual tests
- 🧠 Reflection: Clear separation between authentication (401) and authorization (403) improves API security and debugging. Comprehensive logging enables security monitoring without exposing sensitive data.

## Evaluation notes (flywheel)

- Failure modes observed: None - implementation followed existing patterns and security best practices
- Graders run and results (PASS/FAIL): Not applicable - manual testing required
- Prompt variant (if applicable): Standard implementation prompt with detailed task breakdown
- Next experiment (smallest change to try): Consider adding rate limiting for repeated authorization failures to detect potential attacks
