# Todo Full-Stack Web Application Constitution

<!--
Sync Impact Report:
- Version: Initial creation → 1.0.0
- Rationale: First constitution for Todo Full-Stack Web Application project
- Modified principles: N/A (initial creation)
- Added sections: All core principles, technology constraints, security constraints, development workflow, governance
- Removed sections: N/A
- Templates requiring updates:
  ✅ spec-template.md - reviewed, aligns with spec-first principle
  ✅ plan-template.md - reviewed, aligns with constitution check requirement
  ✅ tasks-template.md - reviewed, aligns with workflow and testing principles
- Follow-up TODOs: None
-->

## Core Principles

### I. Spec-First Development (NON-NEGOTIABLE)

No implementation work may begin before specification approval. Every feature MUST have an approved specification document that defines user scenarios, requirements, and success criteria. This principle ensures alignment between stakeholders and prevents wasted implementation effort on misunderstood requirements.

**Rationale**: Prevents rework, ensures traceability, and maintains clear separation between business understanding and technical implementation.

### II. Deterministic Backend Behavior

API contracts are the single source of truth for system behavior. The backend MUST behave predictably and consistently according to documented contracts. All API responses, error codes, and data structures MUST be explicitly defined and versioned.

**Rationale**: Enables independent frontend/backend development, simplifies testing, and prevents integration surprises.

### III. Security-By-Design

Authentication and authorization MUST be enforced at every layer of the application. Security is not optional or added later—it is a foundational requirement from the first line of code.

**Requirements**:
- All API endpoints require valid JWT authentication (after auth is enabled)
- User data isolation enforced at database query level
- No trust of client-side user identifiers
- Proper HTTP status codes for security events (401, 403)

**Rationale**: Prevents data leakage, unauthorized access, and security vulnerabilities that are costly to fix retroactively.

### IV. User Isolation (NON-NEGOTIABLE)

No data leakage across users under any circumstance. Every database query, API response, and frontend display MUST be scoped to the authenticated user's identity. Cross-user data access is a critical failure.

**Requirements**:
- Database queries MUST filter by authenticated user ID
- JWT user ID MUST be validated against request context
- Task ownership enforced at query and mutation level
- Frontend MUST NOT assume user identity without backend verification

**Rationale**: Protects user privacy, ensures compliance, and maintains trust in the application.

### V. Automation Over Manual Coding

All code MUST be generated via Claude Code using the Agentic Dev Stack workflow. Manual coding is prohibited to ensure consistency, traceability, and adherence to specifications.

**Rationale**: Maintains quality, reduces human error, ensures all code maps to approved specifications, and enables full traceability from requirement to implementation.

### VI. Traceability

Every feature, API endpoint, database table, and UI component MUST map directly to a specification requirement. No orphaned code or undocumented features are permitted.

**Rationale**: Enables impact analysis, simplifies maintenance, and ensures all work delivers documented value.

## Technology Constraints

**Frontend**: Next.js 16+ using App Router (React Server Components and Client Components)

**Backend**: Python FastAPI with SQLModel ORM

**Database**: Neon Serverless PostgreSQL

**Authentication**: Better Auth with JWT tokens
- Shared secret via environment variable `BETTER_AUTH_SECRET`
- JWT passed via `Authorization: Bearer <token>` header
- Backend validates JWT signature and expiry on every protected request

**Code Generation**: All implementation generated via Claude Code (no manual coding)

**Rationale**: These technologies are selected for their compatibility with the Agentic Dev Stack workflow, serverless deployment model, and strong type safety guarantees.

## Security Constraints

### Authentication Requirements

- All API endpoints MUST require a valid JWT after authentication is enabled
- JWT MUST be passed using `Authorization: Bearer <token>` header
- Backend MUST validate JWT signature and expiry on every request
- User ID from JWT MUST be matched against request context
- Requests without valid authentication receive `401 Unauthorized`

### Authorization Requirements

- Task ownership MUST be enforced at query and mutation level
- Database queries MUST filter by authenticated user ID
- Frontend MUST NOT trust client-side user IDs without backend verification
- Cross-user data access attempts MUST return `403 Forbidden`

### Error Handling

- Use correct HTTP status codes: `401` (Unauthorized), `403` (Forbidden), `404` (Not Found), `422` (Validation Error), `500` (Server Error)
- Never expose internal error details or stack traces to clients
- Log all security events for audit purposes

### Secrets Management

- No hardcoded secrets or tokens in code
- All secrets MUST be externalized via environment variables
- Environment configuration MUST be documented in `.env.example`

## Development Workflow

### Agentic Dev Stack Process (MANDATORY)

All features MUST follow this workflow strictly:

1. **Write Specification** (`/sp.specify`): Define user scenarios, requirements, success criteria
2. **Generate Architectural Plan** (`/sp.plan`): Design technical approach, data models, API contracts
3. **Break Into Tasks** (`/sp.tasks`): Create actionable, testable task list
4. **Implement via Specialized Agents**: Delegate to domain-specific agents (NO manual coding)
5. **Review Process**: Validate prompts, iterations, and outputs

### Workflow Constraints

- Each spec MUST be completed and validated before moving to the next phase
- No frontend assumptions beyond what the backend API guarantees
- No shared database session between frontend and backend
- Environment configuration MUST be externalized (no hardcoded secrets)
- All architectural decisions MUST be documented in ADRs when significant

### Agent Delegation (MANDATORY)

Domain-specific work MUST be delegated to specialized agents:

- **Authentication**: `secure-auth-handler` (Better Auth, JWT, signup/signin)
- **Frontend**: `nextjs-ui-generator` (Next.js pages, React components, UI)
- **Database**: `neon-db-expert` (schema design, migrations, query optimization)
- **Backend API**: `fastapi-backend-dev` (endpoints, validation, business logic)

**Rationale**: Specialized agents ensure domain expertise, consistency, and adherence to best practices.

## Success Criteria

### Functional Requirements

- All 5 basic-level todo features implemented as a web application
- Fully functional REST API with user-scoped data
- Persistent storage using Neon PostgreSQL
- Secure multi-user authentication with JWT
- Frontend correctly reflects authenticated user state

### Security Requirements

- Unauthorized access is impossible across all layers
- No data leakage between users under any circumstance
- All protected endpoints validate JWT tokens
- Proper HTTP status codes for all error scenarios

### Process Requirements

- All specs pass review without missing or ambiguous requirements
- All implementation work traceable to approved specifications
- All architectural decisions documented in ADRs
- All significant interactions captured in PHRs (Prompt History Records)

## Governance

### Amendment Process

This constitution supersedes all other development practices. Amendments require:

1. Documentation of proposed change with rationale
2. Impact analysis on existing specifications and implementations
3. Approval from project stakeholders
4. Migration plan for affected code (if applicable)
5. Version increment following semantic versioning

### Versioning Policy

- **MAJOR**: Backward incompatible governance/principle removals or redefinitions
- **MINOR**: New principle/section added or materially expanded guidance
- **PATCH**: Clarifications, wording, typo fixes, non-semantic refinements

### Compliance Review

- All PRs and code reviews MUST verify compliance with this constitution
- Complexity and deviations MUST be justified in writing
- Constitution violations are blocking issues that prevent merge

### Runtime Guidance

For day-to-day development guidance, refer to `CLAUDE.md` in the repository root. The constitution defines "what" and "why"; runtime guidance defines "how" for specific tools and workflows.

---

**Version**: 1.0.0 | **Ratified**: 2026-01-31 | **Last Amended**: 2026-01-31
