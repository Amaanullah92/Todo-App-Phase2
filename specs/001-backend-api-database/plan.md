# Implementation Plan: Backend API & Database

**Branch**: `001-backend-api-database` | **Date**: 2026-01-31 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-backend-api-database/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a RESTful backend API for a multi-user todo application with persistent storage. The API provides CRUD operations for tasks (create, read, update, delete, complete) with user-scoped data isolation. Each task belongs to a single user identified by user_id in the URL path. The backend is stateless, with deterministic behavior and structured error handling. Database persistence uses Neon Serverless PostgreSQL with SQLModel ORM. Authentication is deferred to a future specification - user_id is treated as trusted input at this stage.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI 0.109+, SQLModel 0.0.14+, psycopg2-binary 2.9+, pydantic 2.5+
**Storage**: Neon Serverless PostgreSQL (cloud-hosted)
**Testing**: pytest 7.4+, httpx 0.26+ (for API testing)
**Target Platform**: Linux server (containerized deployment)
**Project Type**: Web application (backend only - frontend in separate spec)
**Performance Goals**: <500ms response time for all operations, 100+ concurrent requests without degradation
**Constraints**: Stateless backend, no session storage, environment-based configuration, user_id scoped queries
**Scale/Scope**: Single backend service, 6 REST endpoints, 1 database table (tasks), ~500 LOC

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Spec-First Development ✅
- Specification approved and validated (specs/001-backend-api-database/spec.md)
- All user scenarios, requirements, and success criteria defined
- No implementation work started before spec approval

### Principle II: Deterministic Backend Behavior ✅
- API contracts will be explicitly defined in Phase 1 (contracts/)
- All endpoints, request/response formats, and error codes documented
- Backend behavior predictable and testable

### Principle III: Security-By-Design ⚠️ DEFERRED
- Authentication and JWT validation explicitly deferred to future spec
- User_id treated as trusted input (documented assumption)
- Security will be layered in subsequent specification
- **Justification**: Building stable API contract first, then adding auth layer

### Principle IV: User Isolation ✅
- All database queries scoped to user_id from URL path
- Cross-user access returns 404 (task not found)
- No data leakage between users

### Principle V: Automation Over Manual Coding ✅
- Implementation via fastapi-backend-dev agent (specialized for FastAPI)
- Database schema via neon-db-expert agent
- No manual coding permitted

### Principle VI: Traceability ✅
- All endpoints map to functional requirements (FR-002 through FR-007)
- Task model maps to FR-001
- Validation rules map to FR-008 through FR-012

**Gate Status**: ✅ PASS (with documented security deferral)

## Project Structure

### Documentation (this feature)

```text
specs/001-backend-api-database/
├── spec.md              # Feature specification (completed)
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (technology decisions)
├── data-model.md        # Phase 1 output (Task entity definition)
├── quickstart.md        # Phase 1 output (setup and testing guide)
├── contracts/           # Phase 1 output (OpenAPI specs)
│   └── tasks-api.yaml   # REST API contract for task endpoints
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   └── task.py          # SQLModel Task entity
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI app initialization
│   │   └── routes/
│   │       └── tasks.py     # Task CRUD endpoints
│   ├── database/
│   │   ├── __init__.py
│   │   └── connection.py    # Database connection setup
│   └── schemas/
│       └── task.py          # Pydantic request/response schemas
├── tests/
│   ├── contract/
│   │   └── test_tasks_api.py    # API contract tests
│   ├── integration/
│   │   └── test_task_crud.py    # End-to-end CRUD tests
│   └── unit/
│       └── test_task_model.py   # Model validation tests
├── .env.example         # Environment variable template
├── requirements.txt     # Python dependencies
└── README.md           # Backend setup instructions

frontend/
└── [Deferred to future specification]
```

**Structure Decision**: Web application structure with backend-only implementation for this specification. Frontend will be added in a separate specification (Spec 2). The backend is organized by concern: models (database entities), api (HTTP layer), database (connection management), and schemas (validation). This separation enables independent testing and follows FastAPI best practices.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations requiring justification. Security deferral is documented in assumptions and aligns with phased implementation approach (stable API contract first, then security layer).

## Post-Phase 1 Constitution Check

*Re-evaluation after design and contracts are complete*

### Principle I: Spec-First Development ✅
- Specification remains the source of truth
- All design artifacts (data-model.md, contracts/, quickstart.md) trace back to spec requirements
- No implementation started - only design artifacts created

### Principle II: Deterministic Backend Behavior ✅
- **COMPLETED**: API contracts explicitly defined in contracts/tasks-api.yaml
- All 6 endpoints documented with request/response schemas
- HTTP status codes (200, 201, 204, 404, 422, 500) specified for all scenarios
- OpenAPI 3.0.3 specification provides machine-readable contract
- Backend behavior fully predictable and testable

### Principle III: Security-By-Design ⚠️ DEFERRED (No Change)
- Authentication still deferred to future specification
- User_id remains trusted input for this implementation
- Migration path documented in research.md
- API contract designed to accommodate future auth (JWT header addition)

### Principle IV: User Isolation ✅
- **VERIFIED**: All query patterns in data-model.md include user_id filtering
- Database indexes support user_id scoped queries
- API contracts enforce user_id in URL path for all endpoints
- Cross-user access returns 404 (no information leakage)

### Principle V: Automation Over Manual Coding ✅
- Implementation will use fastapi-backend-dev agent (FastAPI endpoints)
- Database schema will use neon-db-expert agent (PostgreSQL setup)
- All code generation via Claude Code agents

### Principle VI: Traceability ✅
- **VERIFIED**: Complete traceability established
  - FR-001 → Task model in data-model.md
  - FR-002 → GET /api/{user_id}/tasks in contracts/tasks-api.yaml
  - FR-003 → POST /api/{user_id}/tasks in contracts/tasks-api.yaml
  - FR-004 → GET /api/{user_id}/tasks/{id} in contracts/tasks-api.yaml
  - FR-005 → PUT /api/{user_id}/tasks/{id} in contracts/tasks-api.yaml
  - FR-006 → DELETE /api/{user_id}/tasks/{id} in contracts/tasks-api.yaml
  - FR-007 → PATCH /api/{user_id}/tasks/{id}/complete in contracts/tasks-api.yaml
  - FR-008 to FR-012 → Validation schemas in data-model.md and contracts/
  - FR-014 to FR-016 → HTTP status codes in contracts/tasks-api.yaml
  - FR-017 to FR-020 → Database patterns in data-model.md

**Final Gate Status**: ✅ PASS - All principles satisfied (with documented security deferral)

## Phase Summary

### Phase 0: Research ✅ COMPLETE
- **Output**: research.md
- **Key Decisions**:
  - FastAPI for web framework (performance, validation, docs)
  - SQLModel for ORM (type safety, reduced boilerplate)
  - Neon Serverless PostgreSQL (serverless, connection pooling)
  - pytest + httpx for testing
- **Best Practices Documented**:
  - Database connection management with lifespan events
  - User isolation via query filtering
  - Error handling with consistent HTTP status codes
  - Validation with Pydantic models
  - Automatic timestamp management

### Phase 1: Design & Contracts ✅ COMPLETE
- **Output**: data-model.md, contracts/tasks-api.yaml, quickstart.md
- **Data Model**:
  - Task entity with 7 fields (id, title, description, completed, user_id, created_at, updated_at)
  - Validation rules for all fields
  - Database schema with indexes
  - SQLModel and Pydantic schema definitions
- **API Contracts**:
  - OpenAPI 3.0.3 specification
  - 6 REST endpoints fully documented
  - Request/response schemas with examples
  - Error responses for all scenarios
- **Quickstart Guide**:
  - Environment setup instructions
  - Database configuration
  - API testing examples (cURL, Python, interactive docs)
  - Verification checklist
  - Troubleshooting guide

### Phase 2: Tasks ⏭️ NEXT
- **Command**: `/sp.tasks`
- **Output**: tasks.md (actionable task list)
- **Purpose**: Break down implementation into specific, testable tasks for agent execution

## Implementation Readiness

**Ready for Implementation**: ✅ YES

All design artifacts are complete and validated:
- ✅ Technical stack decided and documented
- ✅ Data model defined with validation rules
- ✅ API contracts specified (OpenAPI 3.0.3)
- ✅ Database schema designed with indexes
- ✅ Setup and testing guide created
- ✅ Agent context updated with technology stack
- ✅ Constitution compliance verified

**Next Step**: Run `/sp.tasks` to generate the implementation task list, then delegate to specialized agents:
- **neon-db-expert**: Database setup, schema creation, connection configuration
- **fastapi-backend-dev**: API endpoint implementation, validation, error handling

## Artifacts Generated

| Artifact | Path | Purpose | Status |
|----------|------|---------|--------|
| Implementation Plan | plan.md | This document | ✅ Complete |
| Research | research.md | Technology decisions and best practices | ✅ Complete |
| Data Model | data-model.md | Task entity definition and validation | ✅ Complete |
| API Contracts | contracts/tasks-api.yaml | OpenAPI 3.0.3 specification | ✅ Complete |
| Quickstart Guide | quickstart.md | Setup and testing instructions | ✅ Complete |
| Agent Context | CLAUDE.md | Updated with tech stack | ✅ Complete |
| Task List | tasks.md | Implementation tasks | ⏭️ Next (/sp.tasks) |
