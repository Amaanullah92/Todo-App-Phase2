# Implementation Plan: Authentication & User Isolation

**Branch**: `002-auth-user-isolation` | **Date**: 2026-02-01 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-auth-user-isolation/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Layer secure, stateless JWT-based authentication and authorization on top of the existing FastAPI backend. Integrate Better Auth-issued JWT tokens, verify signatures using shared secret, extract user identity, and enforce strict user-level data isolation across all task operations. Authentication wraps existing functionality without modifying API contracts, ensuring security checks precede all business logic execution.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI 0.109+, SQLModel 0.0.14+, PyJWT 2.8+ (for JWT decoding/verification), python-dotenv (for environment variables)
**Storage**: Neon Serverless PostgreSQL (existing, requires user_id/owner_id column in tasks table)
**Testing**: pytest with pytest-asyncio for async endpoint testing
**Target Platform**: Linux server (backend API service)
**Project Type**: Web application (backend component only - frontend covered in separate spec)
**Performance Goals**: <500ms response time for authenticated requests (including token verification), <100ms for unauthenticated request rejection
**Constraints**: Stateless authentication (no server-side session storage), JWT-only authentication (no cookies or session tokens), centralized security logic (middleware or dependency injection)
**Scale/Scope**: Support 1000 concurrent authenticated requests, protect all existing task CRUD endpoints, zero cross-user data leakage tolerance

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle Compliance

| Principle | Status | Notes |
|-----------|--------|-------|
| **I. Spec-First Development** | ✅ PASS | Approved specification exists at `specs/002-auth-user-isolation/spec.md` with complete user scenarios, requirements, and success criteria |
| **II. Deterministic Backend Behavior** | ✅ PASS | Authentication layer wraps existing API contracts without modifying them. All security responses (401, 403) are explicitly defined in spec |
| **III. Security-By-Design** | ✅ PASS | This feature implements foundational security requirements: JWT validation, user isolation, proper HTTP status codes |
| **IV. User Isolation** | ✅ PASS | Core purpose of this feature is to enforce user isolation at database query level with JWT-based identity verification |
| **V. Automation Over Manual Coding** | ✅ PASS | Implementation will be delegated to `secure-auth-handler` and `fastapi-backend-dev` specialized agents |
| **VI. Traceability** | ✅ PASS | All 18 functional requirements map directly to implementation tasks. No orphaned security code permitted |

### Technology Compliance

| Constraint | Status | Notes |
|------------|--------|-------|
| **Backend: FastAPI + SQLModel** | ✅ PASS | Authentication layer integrates with existing FastAPI backend |
| **Database: Neon PostgreSQL** | ✅ PASS | User isolation enforced at query level using existing database |
| **Authentication: Better Auth + JWT** | ✅ PASS | Core technology for this feature - JWT verification with shared secret |
| **Code Generation: Claude Code** | ✅ PASS | All implementation via specialized agents (no manual coding) |

### Security Compliance

| Requirement | Status | Notes |
|-------------|--------|-------|
| **JWT validation on all protected endpoints** | ✅ PASS | FR-001 through FR-009 define comprehensive JWT verification |
| **User ID from JWT matched against context** | ✅ PASS | FR-010 through FR-013 enforce ownership validation |
| **Correct HTTP status codes** | ✅ PASS | 401 for authentication failures, 403 for authorization failures |
| **No hardcoded secrets** | ✅ PASS | BETTER_AUTH_SECRET externalized via environment variable |
| **Database queries filtered by user ID** | ✅ PASS | FR-010 mandates filtering all task queries by authenticated user_id |

### Gate Result: ✅ **PASSED** - No violations detected. Feature aligns with all constitution principles.

## Project Structure

### Documentation (this feature)

```text
specs/002-auth-user-isolation/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
│   └── auth-api.yaml    # Authentication API contract (OpenAPI)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── api/
│   │   ├── main.py                    # FastAPI app entry point (MODIFY: add auth middleware)
│   │   ├── routes/
│   │   │   ├── tasks.py               # Task CRUD endpoints (MODIFY: add auth dependency)
│   │   │   └── __init__.py
│   │   └── __init__.py
│   ├── auth/                          # NEW: Authentication module
│   │   ├── jwt_handler.py             # JWT verification logic
│   │   ├── dependencies.py            # FastAPI auth dependencies
│   │   ├── middleware.py              # Optional: auth middleware
│   │   └── __init__.py
│   ├── database/
│   │   ├── connection.py              # Database connection (EXISTING)
│   │   ├── init_db.py                 # Database initialization (EXISTING)
│   │   └── __init__.py
│   ├── models/
│   │   ├── task.py                    # Task SQLModel (MODIFY: ensure user_id/owner_id column)
│   │   └── __init__.py
│   ├── schemas/
│   │   ├── task.py                    # Task Pydantic schemas (EXISTING)
│   │   ├── auth.py                    # NEW: Auth-related schemas (AuthUser, TokenPayload)
│   │   └── __init__.py
│   └── __init__.py
├── tests/
│   ├── test_auth.py                   # NEW: Authentication tests
│   ├── test_user_isolation.py         # NEW: User isolation tests
│   └── test_tasks.py                  # MODIFY: Add auth to existing task tests
├── .env                               # Environment variables (add BETTER_AUTH_SECRET)
├── .env.example                       # Example env file (document BETTER_AUTH_SECRET)
├── requirements.txt                   # Python dependencies (add PyJWT)
└── README.md                          # Documentation (update with auth setup)
```

**Structure Decision**: Web application (backend only). This feature adds authentication layer to existing backend structure without modifying API contracts. New `auth/` module centralizes JWT verification logic. Existing `api/routes/tasks.py` endpoints will be modified to require authentication via FastAPI dependency injection. Database models will be verified/updated to include user_id/owner_id column for task ownership.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**No violations detected.** This feature aligns with all constitution principles and introduces no unnecessary complexity.

## Phase 0 & 1 Completion Summary

### Phase 0: Research (Completed)

**Artifact**: `research.md`

**Key Decisions Documented**:
1. JWT Library: PyJWT 2.8+ (industry standard, lightweight, secure)
2. Auth Pattern: FastAPI Dependency Injection (declarative, reusable, type-safe)
3. Token Claims: user_id, email, exp (minimum required for identity and filtering)
4. Error Codes: 401 (authentication), 403 (authorization) - HTTP spec compliance
5. Query Filtering: SQLModel WHERE clause (enforces isolation at data layer)
6. Secret Management: Environment variables (12-factor app, deployment-friendly)
7. Testing: Multi-layer approach (unit, integration, e2e, security)

**Dependencies Identified**:
- PyJWT==2.8.0
- python-dotenv==1.0.0

### Phase 1: Design & Contracts (Completed)

**Artifacts Created**:

1. **data-model.md**: Defines authentication data structures
   - AuthUser schema (runtime representation of authenticated user)
   - TokenPayload schema (decoded JWT structure)
   - Task model requirements (owner_id column for user isolation)
   - Database migration strategy for owner_id column

2. **contracts/auth-api.yaml**: OpenAPI specification
   - Authentication requirements (Bearer token)
   - Error response schemas (401, 403, 404, 422)
   - Protected endpoint contracts (all task CRUD operations)
   - Security scheme definitions

3. **quickstart.md**: Developer implementation guide
   - Environment setup instructions
   - Step-by-step implementation guide
   - Code examples for all components
   - Testing strategies (manual and automated)
   - Troubleshooting common issues

4. **Agent Context Updated**: CLAUDE.md
   - Added PyJWT 2.8+ to active technologies
   - Added python-dotenv to dependencies
   - Documented authentication requirements

## Constitution Check Re-Evaluation (Post-Design)

*Re-checking compliance after Phase 1 design completion*

### Design Compliance Review

| Principle | Status | Post-Design Notes |
|-----------|--------|-------------------|
| **I. Spec-First Development** | ✅ PASS | Design artifacts (data-model, contracts, quickstart) all trace back to approved spec requirements |
| **II. Deterministic Backend Behavior** | ✅ PASS | API contracts explicitly define all authentication responses. OpenAPI spec documents all error scenarios |
| **III. Security-By-Design** | ✅ PASS | JWT verification centralized in auth module. All endpoints protected via dependency injection. No security as afterthought |
| **IV. User Isolation** | ✅ PASS | Database query filtering enforced at SQLModel level. owner_id column indexed for performance. Cross-user access returns 403 |
| **V. Automation Over Manual Coding** | ✅ PASS | Implementation will be delegated to secure-auth-handler and fastapi-backend-dev agents (documented in quickstart) |
| **VI. Traceability** | ✅ PASS | All design artifacts map to spec requirements. No orphaned components. Clear implementation path defined |

### Technical Compliance Review

| Constraint | Status | Post-Design Notes |
|------------|--------|-------------------|
| **Backend: FastAPI + SQLModel** | ✅ PASS | Auth module integrates seamlessly with existing FastAPI structure. Uses FastAPI dependency injection pattern |
| **Database: Neon PostgreSQL** | ✅ PASS | Migration strategy defined for owner_id column. Index created for query performance |
| **Authentication: Better Auth + JWT** | ✅ PASS | JWT verification logic documented. Shared secret pattern established. Token structure validated |
| **Code Generation: Claude Code** | ✅ PASS | Quickstart provides implementation guide for agents. All code examples follow FastAPI best practices |

### Security Compliance Review

| Requirement | Status | Post-Design Notes |
|-------------|--------|-------------------|
| **JWT validation on all protected endpoints** | ✅ PASS | Dependency injection ensures automatic validation. HTTPBearer security scheme enforces token presence |
| **User ID from JWT matched against context** | ✅ PASS | AuthUser object carries verified user_id. All queries filter by owner_id == user_id |
| **Correct HTTP status codes** | ✅ PASS | OpenAPI contract defines 401/403 responses. Error handling documented in quickstart |
| **No hardcoded secrets** | ✅ PASS | BETTER_AUTH_SECRET loaded from environment. .env.example documents required variables |
| **Database queries filtered by user ID** | ✅ PASS | All query examples in quickstart include WHERE owner_id = user_id clause |

### Gate Result: ✅ **PASSED** - Design maintains full compliance with constitution. No violations introduced.

## Implementation Readiness

### Ready for Phase 2 (Task Generation)

**Prerequisites Met**:
- ✅ Specification approved (spec.md)
- ✅ Research completed (research.md)
- ✅ Data models defined (data-model.md)
- ✅ API contracts documented (contracts/auth-api.yaml)
- ✅ Implementation guide created (quickstart.md)
- ✅ Agent context updated (CLAUDE.md)
- ✅ Constitution compliance verified (twice)

**Next Command**: `/sp.tasks` - Generate actionable task list for implementation

### Agent Delegation Strategy

**Primary Agent**: `secure-auth-handler`
- Implement JWT verification logic (auth/jwt_handler.py)
- Create FastAPI dependencies (auth/dependencies.py)
- Create authentication schemas (schemas/auth.py)
- Write authentication tests (tests/test_auth.py)

**Secondary Agent**: `fastapi-backend-dev`
- Modify task endpoints to require authentication
- Update Task model with owner_id column
- Implement user isolation in database queries
- Write user isolation tests (tests/test_user_isolation.py)

**Coordination**: secure-auth-handler completes auth infrastructure first, then fastapi-backend-dev integrates it into existing endpoints.

## Risk Analysis

### Technical Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| BETTER_AUTH_SECRET mismatch between frontend/backend | Medium | High | Document in .env.example, add validation on startup |
| Missing owner_id column in production database | Low | High | Include migration check in deployment checklist |
| Token expiration during long-running requests | Low | Medium | Document token refresh strategy for future enhancement |
| Performance impact of JWT verification on every request | Low | Low | PyJWT is fast (<1ms), caching not needed for stateless tokens |

### Security Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Timing attack on signature verification | Low | Medium | PyJWT uses constant-time comparison (built-in) |
| Token interception over HTTP | High (if HTTP) | Critical | Enforce HTTPS in production (document in deployment guide) |
| Cross-user data leakage due to missing filter | Low | Critical | Comprehensive test coverage for user isolation scenarios |
| Secret key exposure in logs or errors | Low | High | Never log tokens or secrets, sanitize error messages |

### Process Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Agent generates code that bypasses auth | Low | Critical | Code review checklist includes auth verification |
| Tests pass but real tokens fail | Medium | High | Use real JWT tokens in integration tests, not mocks |
| Frontend and backend auth implementation diverge | Medium | High | Share OpenAPI contract with frontend team |

## Success Criteria Validation

### Functional Requirements Coverage

All 18 functional requirements from spec.md are addressed in design:

- **FR-001 to FR-009**: JWT verification logic (jwt_handler.py, dependencies.py)
- **FR-010 to FR-013**: User isolation (database query filtering in quickstart examples)
- **FR-014**: Token verification before business logic (dependency injection pattern)
- **FR-015**: Stateless authentication (no session storage in design)
- **FR-016**: Centralized auth logic (auth module)
- **FR-017**: Appropriate error messages (OpenAPI contract defines all error responses)
- **FR-018**: JWT claims validation (TokenPayload schema)

### Success Criteria Mapping

All 8 success criteria from spec.md have implementation paths:

- **SC-001**: <500ms response time → PyJWT verification is <1ms, well within budget
- **SC-002**: <100ms rejection → Early return in dependency, no DB queries for invalid tokens
- **SC-003**: Zero cross-user leakage → WHERE owner_id clause enforced in all queries
- **SC-004**: 100% token validation → Dependency injection ensures no bypass possible
- **SC-005**: 1000 concurrent requests → Stateless design scales horizontally
- **SC-006**: Zero cross-user access → Comprehensive test suite in quickstart
- **SC-007**: Reusable auth logic → Single dependency used across all endpoints
- **SC-008**: 100% failure logging → Error handling in jwt_handler.py includes logging

## Next Steps

1. **Run `/sp.tasks`**: Generate detailed implementation task list
2. **Delegate to Agents**:
   - Launch `secure-auth-handler` for auth infrastructure
   - Launch `fastapi-backend-dev` for endpoint integration
3. **Validation**: Run test suite to verify authentication and user isolation
4. **Documentation**: Update README.md with authentication setup instructions
5. **Integration**: Coordinate with frontend team for JWT token integration
