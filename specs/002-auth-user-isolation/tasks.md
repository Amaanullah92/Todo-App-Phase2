# Tasks: Authentication & User Isolation

**Input**: Design documents from `/specs/002-auth-user-isolation/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/auth-api.yaml

**Tests**: Tests are NOT explicitly requested in the specification, so test tasks are excluded from this implementation plan.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/src/`, `backend/tests/`
- All paths are relative to repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency installation

- [x] T001 Add PyJWT==2.8.0 to backend/requirements.txt
- [x] T002 Add python-dotenv==1.0.0 to backend/requirements.txt
- [x] T003 Install new dependencies with pip install -r backend/requirements.txt
- [x] T004 Add BETTER_AUTH_SECRET to backend/.env (must match frontend secret)
- [x] T005 Update backend/.env.example to document BETTER_AUTH_SECRET requirement
- [x] T006 Create backend/src/auth/ directory structure with __init__.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core authentication infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T007 [P] Create AuthUser schema in backend/src/schemas/auth.py (Pydantic model with user_id and email fields)
- [x] T008 [P] Create TokenPayload schema in backend/src/schemas/auth.py (Pydantic model for decoded JWT structure)
- [x] T009 Implement JWT verification function in backend/src/auth/jwt_handler.py (decode, verify signature, validate expiration, extract claims)
- [x] T010 Create AuthenticationError exception class in backend/src/auth/jwt_handler.py (401 status with WWW-Authenticate header)
- [x] T011 Create get_current_user dependency in backend/src/auth/dependencies.py (FastAPI dependency using HTTPBearer)
- [x] T012 Verify Task model has owner_id column in backend/src/models/task.py (add if missing, ensure indexed)
- [x] T013 Create database migration script to add owner_id column to tasks table if missing (ALTER TABLE with index creation)
- [x] T014 Run database migration to add owner_id column and index (execute migration script against Neon database)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Authenticated API Access (Priority: P1) 🎯 MVP

**Goal**: Enable authenticated users to access their personal task list through the API with JWT token verification

**Independent Test**: Obtain a JWT token from Better Auth, make API requests with Authorization header, verify responses contain only authenticated user's tasks

### Implementation for User Story 1

- [x] T015 [US1] Modify GET /api/tasks endpoint in backend/src/api/routes/tasks.py to require authentication (add get_current_user dependency)
- [x] T016 [US1] Update GET /api/tasks query to filter by owner_id == current_user.user_id in backend/src/api/routes/tasks.py
- [x] T017 [US1] Modify POST /api/tasks endpoint in backend/src/api/routes/tasks.py to require authentication (add get_current_user dependency)
- [x] T018 [US1] Update POST /api/tasks to set owner_id from current_user.user_id in backend/src/api/routes/tasks.py
- [x] T019 [US1] Modify GET /api/tasks/{task_id} endpoint in backend/src/api/routes/tasks.py to require authentication (add get_current_user dependency)
- [x] T020 [US1] Update GET /api/tasks/{task_id} query to filter by owner_id == current_user.user_id in backend/src/api/routes/tasks.py
- [x] T021 [US1] Modify PUT /api/tasks/{task_id} endpoint in backend/src/api/routes/tasks.py to require authentication (add get_current_user dependency)
- [x] T022 [US1] Update PUT /api/tasks/{task_id} to verify owner_id == current_user.user_id before update in backend/src/api/routes/tasks.py
- [x] T023 [US1] Modify DELETE /api/tasks/{task_id} endpoint in backend/src/api/routes/tasks.py to require authentication (add get_current_user dependency)
- [x] T024 [US1] Update DELETE /api/tasks/{task_id} to verify owner_id == current_user.user_id before delete in backend/src/api/routes/tasks.py

**Checkpoint**: At this point, User Story 1 should be fully functional - authenticated users can perform all CRUD operations on their own tasks

---

## Phase 4: User Story 2 - Unauthorized Access Prevention (Priority: P2)

**Goal**: Reject unauthenticated or invalid token requests immediately without processing business logic

**Independent Test**: Make API requests without token, with malformed token, or with expired token, verify all receive 401 Unauthorized responses

### Implementation for User Story 2

- [x] T025 [US2] Add error handling for missing Authorization header in backend/src/auth/dependencies.py (return 401 with "Authentication required")
- [x] T026 [US2] Add error handling for malformed JWT tokens in backend/src/auth/jwt_handler.py (return 401 with "Invalid token")
- [x] T027 [US2] Add error handling for expired JWT tokens in backend/src/auth/jwt_handler.py (return 401 with "Token expired")
- [x] T028 [US2] Add error handling for missing required claims in backend/src/auth/jwt_handler.py (return 401 with "Invalid token claims")
- [x] T029 [US2] Add logging for authentication failures in backend/src/auth/jwt_handler.py (log without exposing tokens)
- [x] T030 [US2] Verify BETTER_AUTH_SECRET is loaded on startup in backend/src/api/main.py (raise error if missing)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work - authenticated users can access their data, unauthenticated requests are rejected

---

## Phase 5: User Story 3 - Data Isolation Enforcement (Priority: P3)

**Goal**: Prevent authenticated users from accessing or modifying other users' tasks with 403 Forbidden responses

**Independent Test**: Authenticate as User A, attempt to access/modify a task belonging to User B, verify request is rejected with 403 Forbidden

### Implementation for User Story 3

- [x] T031 [US3] Create AuthorizationError exception class in backend/src/auth/jwt_handler.py (403 status with "Access denied" message)
- [x] T032 [US3] Update GET /api/tasks/{task_id} to return 403 if task not found or belongs to different user in backend/src/api/routes/tasks.py
- [x] T033 [US3] Update PUT /api/tasks/{task_id} to return 403 if task not found or belongs to different user in backend/src/api/routes/tasks.py
- [x] T034 [US3] Update DELETE /api/tasks/{task_id} to return 403 if task not found or belongs to different user in backend/src/api/routes/tasks.py
- [x] T035 [US3] Verify GET /api/tasks returns only tasks where owner_id matches authenticated user in backend/src/api/routes/tasks.py
- [x] T036 [US3] Add logging for authorization failures (403 responses) in backend/src/api/routes/tasks.py

**Checkpoint**: All user stories should now be independently functional - complete authentication and user isolation enforced

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation and final validation

- [x] T037 [P] Update backend/README.md with authentication setup instructions (environment variables, JWT configuration)
- [x] T038 [P] Document API authentication requirements in backend/README.md (how to include JWT token in requests)
- [x] T039 [P] Add troubleshooting section to backend/README.md (common auth errors and solutions)
- [x] T040 Validate all endpoints require authentication except /health in backend/src/api/main.py
- [x] T041 Run manual validation tests per quickstart.md (test with curl using valid/invalid/expired tokens)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User stories can proceed sequentially in priority order (P1 → P2 → P3)
  - Some parallelization possible within each story
- **Polish (Phase 6)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Enhances US1 with comprehensive error handling
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Adds authorization layer on top of US1

### Within Each User Story

**User Story 1 (Authenticated API Access)**:
- T015-T016 (GET /api/tasks) can be done first
- T017-T018 (POST /api/tasks) can be done in parallel with T019-T020
- T019-T020 (GET /api/tasks/{task_id}) can be done in parallel with T017-T018
- T021-T022 (PUT) and T023-T024 (DELETE) can be done in parallel after GET/POST are complete

**User Story 2 (Unauthorized Access Prevention)**:
- T025-T028 (error handling) can be done in parallel
- T029-T030 (logging and validation) can be done after error handling

**User Story 3 (Data Isolation Enforcement)**:
- T031 (AuthorizationError) must be done first
- T032-T034 (endpoint updates) can be done in parallel after T031
- T035-T036 (verification and logging) can be done after endpoint updates

### Parallel Opportunities

- **Phase 1 (Setup)**: T001-T002 (requirements.txt updates) can be done in parallel, T004-T005 (.env updates) can be done in parallel
- **Phase 2 (Foundational)**: T007-T008 (schemas) can be done in parallel, T012-T013 (database work) can be done in parallel with T007-T011
- **Phase 3 (US1)**: Multiple endpoint modifications can be done in parallel by different developers
- **Phase 4 (US2)**: T025-T028 (error handling) can be done in parallel
- **Phase 5 (US3)**: T032-T034 (endpoint updates) can be done in parallel
- **Phase 6 (Polish)**: T037-T039 (documentation) can be done in parallel

---

## Parallel Example: User Story 1

```bash
# After Foundational phase is complete, launch these tasks in parallel:

# Developer A: GET endpoints
Task T015-T016: "Modify GET /api/tasks with authentication"
Task T019-T020: "Modify GET /api/tasks/{task_id} with authentication"

# Developer B: POST endpoint
Task T017-T018: "Modify POST /api/tasks with authentication"

# Developer C: PUT/DELETE endpoints
Task T021-T022: "Modify PUT /api/tasks/{task_id} with authentication"
Task T023-T024: "Modify DELETE /api/tasks/{task_id} with authentication"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T006)
2. Complete Phase 2: Foundational (T007-T014) - CRITICAL, blocks all stories
3. Complete Phase 3: User Story 1 (T015-T024)
4. **STOP and VALIDATE**: Test User Story 1 independently with real JWT tokens
5. Deploy/demo if ready - authenticated users can access their own tasks

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready (T001-T014)
2. Add User Story 1 → Test independently → Deploy/Demo (T015-T024) - MVP!
3. Add User Story 2 → Test independently → Deploy/Demo (T025-T030) - Enhanced error handling
4. Add User Story 3 → Test independently → Deploy/Demo (T031-T036) - Complete isolation
5. Polish → Final validation → Production ready (T037-T041)

### Agent Delegation Strategy

**Primary Agent: secure-auth-handler**
- Phase 2: Foundational tasks (T007-T011) - JWT verification infrastructure
- Phase 4: User Story 2 tasks (T025-T030) - Error handling and logging
- Phase 5: User Story 3 task (T031) - AuthorizationError exception

**Secondary Agent: fastapi-backend-dev**
- Phase 2: Database tasks (T012-T014) - Task model and migration
- Phase 3: User Story 1 tasks (T015-T024) - Endpoint integration
- Phase 5: User Story 3 tasks (T032-T036) - Authorization enforcement

**Coordination**: secure-auth-handler completes foundational auth infrastructure (T007-T011) first, then fastapi-backend-dev integrates it into endpoints (T015-T024), then both agents collaborate on error handling and authorization.

---

## Task Count Summary

- **Total Tasks**: 41
- **Phase 1 (Setup)**: 6 tasks
- **Phase 2 (Foundational)**: 8 tasks (BLOCKING)
- **Phase 3 (User Story 1)**: 10 tasks
- **Phase 4 (User Story 2)**: 6 tasks
- **Phase 5 (User Story 3)**: 6 tasks
- **Phase 6 (Polish)**: 5 tasks

**Parallel Opportunities**: 15 tasks can be executed in parallel (marked with [P] or within parallel groups)

**MVP Scope**: Phases 1-3 (24 tasks) deliver a working authenticated API

---

## Notes

- All tasks follow strict checklist format: `- [ ] [TaskID] [P?] [Story?] Description with file path`
- [P] tasks = different files, no dependencies within phase
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Database migration (T013-T014) is critical - verify owner_id column exists before proceeding
- BETTER_AUTH_SECRET must match between frontend and backend
- All authentication failures should be logged for security monitoring
- Never expose tokens or secrets in logs or error messages
