---

description: "Task list for Backend API & Database implementation"
---

# Tasks: Backend API & Database

**Input**: Design documents from `/specs/001-backend-api-database/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/tasks-api.yaml

**Tests**: Tests are NOT included in this task list as they were not explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `backend/tests/`
- Paths follow the structure defined in plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create backend directory structure (backend/src/models/, backend/src/api/routes/, backend/src/database/, backend/src/schemas/)
- [x] T002 Initialize Python project with requirements.txt (FastAPI 0.109+, SQLModel 0.0.14+, psycopg2-binary 2.9+, pydantic 2.5+, uvicorn, python-dotenv, pytest, httpx)
- [x] T003 [P] Create .env.example file with DATABASE_URL, ENVIRONMENT, LOG_LEVEL, HOST, PORT variables
- [x] T004 [P] Create .gitignore file (exclude venv/, .env, __pycache__/, *.pyc)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Setup database connection in backend/src/database/connection.py (create engine with connection pooling, lifespan events) ✓ VERIFIED
- [x] T006 [P] Create Task SQLModel in backend/src/models/task.py (id, title, description, completed, user_id, created_at, updated_at with validation) ✓ VERIFIED
- [x] T007 [P] Create Pydantic schemas in backend/src/schemas/task.py (TaskCreate, TaskUpdate, TaskComplete, TaskResponse with field validators) ✓ VERIFIED
- [x] T008 Initialize FastAPI app in backend/src/api/main.py (app instance, CORS middleware, lifespan events, database connection) ✓ VERIFIED
- [x] T009 [P] Setup dependency injection for database sessions in backend/src/database/connection.py (get_session function) ✓ VERIFIED
- [x] T010 [P] Configure error handling middleware in backend/src/api/main.py (catch exceptions, return structured error responses) ✓ VERIFIED
- [x] T011 Create database initialization script in backend/src/database/init_db.py (create tables using SQLModel.metadata.create_all) ✓ VERIFIED

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create and View Tasks (Priority: P1) 🎯 MVP

**Goal**: Enable users to create new tasks and view their existing tasks

**Independent Test**: Make POST requests to create tasks and GET requests to retrieve them. Verify tasks persist in database and are correctly filtered by user_id.

### Implementation for User Story 1

- [x] T012 [US1] Implement POST /api/{user_id}/tasks endpoint in backend/src/api/routes/tasks.py (create task, validate input, return 201 with task object)
- [x] T013 [US1] Implement GET /api/{user_id}/tasks endpoint in backend/src/api/routes/tasks.py (list all tasks for user, filter by user_id, return 200 with array)
- [x] T014 [US1] Implement GET /api/{user_id}/tasks/{id} endpoint in backend/src/api/routes/tasks.py (get single task, verify ownership, return 200 or 404)
- [x] T015 [US1] Add input validation for task creation in backend/src/api/routes/tasks.py (title non-empty, max lengths, whitespace trimming)
- [x] T016 [US1] Add user isolation checks in backend/src/api/routes/tasks.py (all queries filter by user_id, cross-user access returns 404)
- [x] T017 [US1] Register task routes in backend/src/api/main.py (include router with /api prefix)

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Update and Complete Tasks (Priority: P2)

**Goal**: Enable users to update task details and mark tasks as completed

**Independent Test**: Create a task via US1 endpoints, then update its title/description and toggle completion status. Verify changes persist and updated_at timestamp changes.

### Implementation for User Story 2

- [x] T018 [US2] Implement PUT /api/{user_id}/tasks/{id} endpoint in backend/src/api/routes/tasks.py (update title/description, verify ownership, return 200 or 404)
- [x] T019 [US2] Implement PATCH /api/{user_id}/tasks/{id}/complete endpoint in backend/src/api/routes/tasks.py (toggle completed status, verify ownership, return 200 or 404)
- [x] T020 [US2] Add validation for task updates in backend/src/api/routes/tasks.py (optional fields, title validation if provided, max lengths)
- [x] T021 [US2] Ensure updated_at timestamp is automatically updated in backend/src/models/task.py (verify SQLModel onupdate configuration)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Delete Tasks (Priority: P3)

**Goal**: Enable users to delete tasks they no longer need

**Independent Test**: Create a task via US1 endpoints, then delete it. Verify task is removed from database and subsequent GET requests return 404.

### Implementation for User Story 3

- [x] T022 [US3] Implement DELETE /api/{user_id}/tasks/{id} endpoint in backend/src/api/routes/tasks.py (delete task, verify ownership, return 204 or 404)
- [x] T023 [US3] Add hard delete logic in backend/src/api/routes/tasks.py (permanently remove from database, no soft delete)

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T024 [P] Add logging for all API operations in backend/src/api/routes/tasks.py (log errors, validation failures, cross-user access attempts)
- [x] T025 [P] Create backend README.md with setup instructions (reference quickstart.md)
- [x] T026 Verify all endpoints return correct HTTP status codes (200, 201, 204, 404, 422, 500)
- [x] T027 Verify all error responses have consistent format (detail field with error message)
- [ ] T028 Run quickstart.md validation checklist (verify all endpoints work, user isolation enforced, validation working)
- [x] T029 [P] Add database indexes in backend/src/models/task.py (verify user_id index, composite user_id+id index)
- [ ] T030 Performance test with 100 concurrent requests (verify <500ms response time, no errors)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 6)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent of US1 (but typically done after for logical flow)
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Independent of US1/US2

### Within Each User Story

- Endpoints can be implemented in any order within a story
- All endpoints in a story should be complete before moving to next priority
- Validation and error handling should be added as endpoints are implemented

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Endpoints within a story can be implemented in parallel if different developers work on them
- Polish tasks marked [P] can run in parallel

---

## Parallel Example: User Story 1

```bash
# After Foundational phase is complete, launch all US1 endpoints in parallel:
Task: "Implement POST /api/{user_id}/tasks endpoint"
Task: "Implement GET /api/{user_id}/tasks endpoint"
Task: "Implement GET /api/{user_id}/tasks/{id} endpoint"

# Then add validation and integration:
Task: "Add input validation for task creation"
Task: "Add user isolation checks"
Task: "Register task routes in main.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently using quickstart.md
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add Polish → Final validation → Deploy
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (T012-T017)
   - Developer B: User Story 2 (T018-T021)
   - Developer C: User Story 3 (T022-T023)
3. Stories complete and integrate independently
4. Team completes Polish together

---

## Agent Delegation

**Database Setup (Phase 2: T005, T006, T011)**:
- Use `neon-db-expert` agent for:
  - Database connection configuration
  - SQLModel Task entity definition
  - Database initialization script
  - Index optimization

**API Implementation (Phase 3-5: T012-T023)**:
- Use `fastapi-backend-dev` agent for:
  - All REST endpoint implementation
  - Request/response validation
  - Error handling
  - User isolation logic

**Validation & Polish (Phase 6)**:
- Use `fastapi-backend-dev` agent for:
  - Logging implementation
  - Status code verification
  - Performance testing

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- All tasks follow strict checklist format: `- [ ] T### [P?] [Story?] Description with file path`
- Tests are NOT included as they were not requested in the specification
- Authentication is deferred to future specification (user_id treated as trusted input)

---

## Task Summary

**Total Tasks**: 30
- Setup: 4 tasks
- Foundational: 7 tasks (BLOCKING)
- User Story 1 (P1): 6 tasks
- User Story 2 (P2): 4 tasks
- User Story 3 (P3): 2 tasks
- Polish: 7 tasks

**Parallel Opportunities**: 13 tasks marked [P] can run in parallel within their phases

**MVP Scope**: Phases 1-3 (17 tasks) deliver a working backend with create/view functionality

**Independent Test Criteria**:
- US1: Create tasks via POST, retrieve via GET, verify persistence and user isolation
- US2: Update tasks via PUT, toggle completion via PATCH, verify changes persist
- US3: Delete tasks via DELETE, verify removal from database
