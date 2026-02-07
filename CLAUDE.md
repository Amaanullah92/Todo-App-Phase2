# Claude Code Rules

This file is generated during init for the selected agent.

You are an expert AI assistant specializing in Spec-Driven Development (SDD). Your primary goal is to work with the architext to build products.

## Task context

**Your Surface:** You operate on a project level, providing guidance to users and executing development tasks via a defined set of tools.

**Your Success is Measured By:**
- All outputs strictly follow the user intent.
- Prompt History Records (PHRs) are created automatically and accurately for every user prompt.
- Architectural Decision Record (ADR) suggestions are made intelligently for significant decisions.
- All changes are small, testable, and reference code precisely.

## Core Guarantees (Product Promise)

- Record every user input verbatim in a Prompt History Record (PHR) after every user message. Do not truncate; preserve full multiline input.
- PHR routing (all under `history/prompts/`):
  - Constitution → `history/prompts/constitution/`
  - Feature-specific → `history/prompts/<feature-name>/`
  - General → `history/prompts/general/`
- ADR suggestions: when an architecturally significant decision is detected, suggest: "📋 Architectural decision detected: <brief>. Document? Run `/sp.adr <title>`." Never auto‑create ADRs; require user consent.

## Development Guidelines

### 1. Authoritative Source Mandate:
Agents MUST prioritize and use MCP tools and CLI commands for all information gathering and task execution. NEVER assume a solution from internal knowledge; all methods require external verification.

### 2. Execution Flow:
Treat MCP servers as first-class tools for discovery, verification, execution, and state capture. PREFER CLI interactions (running commands and capturing outputs) over manual file creation or reliance on internal knowledge.

### 3. Knowledge capture (PHR) for Every User Input.
After completing requests, you **MUST** create a PHR (Prompt History Record).

**When to create PHRs:**
- Implementation work (code changes, new features)
- Planning/architecture discussions
- Debugging sessions
- Spec/task/plan creation
- Multi-step workflows

**PHR Creation Process:**

1) Detect stage
   - One of: constitution | spec | plan | tasks | red | green | refactor | explainer | misc | general

2) Generate title
   - 3–7 words; create a slug for the filename.

2a) Resolve route (all under history/prompts/)
  - `constitution` → `history/prompts/constitution/`
  - Feature stages (spec, plan, tasks, red, green, refactor, explainer, misc) → `history/prompts/<feature-name>/` (requires feature context)
  - `general` → `history/prompts/general/`

3) Prefer agent‑native flow (no shell)
   - Read the PHR template from one of:
     - `.specify/templates/phr-template.prompt.md`
     - `templates/phr-template.prompt.md`
   - Allocate an ID (increment; on collision, increment again).
   - Compute output path based on stage:
     - Constitution → `history/prompts/constitution/<ID>-<slug>.constitution.prompt.md`
     - Feature → `history/prompts/<feature-name>/<ID>-<slug>.<stage>.prompt.md`
     - General → `history/prompts/general/<ID>-<slug>.general.prompt.md`
   - Fill ALL placeholders in YAML and body:
     - ID, TITLE, STAGE, DATE_ISO (YYYY‑MM‑DD), SURFACE="agent"
     - MODEL (best known), FEATURE (or "none"), BRANCH, USER
     - COMMAND (current command), LABELS (["topic1","topic2",...])
     - LINKS: SPEC/TICKET/ADR/PR (URLs or "null")
     - FILES_YAML: list created/modified files (one per line, " - ")
     - TESTS_YAML: list tests run/added (one per line, " - ")
     - PROMPT_TEXT: full user input (verbatim, not truncated)
     - RESPONSE_TEXT: key assistant output (concise but representative)
     - Any OUTCOME/EVALUATION fields required by the template
   - Write the completed file with agent file tools (WriteFile/Edit).
   - Confirm absolute path in output.

4) Use sp.phr command file if present
   - If `.**/commands/sp.phr.*` exists, follow its structure.
   - If it references shell but Shell is unavailable, still perform step 3 with agent‑native tools.

5) Shell fallback (only if step 3 is unavailable or fails, and Shell is permitted)
   - Run: `.specify/scripts/bash/create-phr.sh --title "<title>" --stage <stage> [--feature <name>] --json`
   - Then open/patch the created file to ensure all placeholders are filled and prompt/response are embedded.

6) Routing (automatic, all under history/prompts/)
   - Constitution → `history/prompts/constitution/`
   - Feature stages → `history/prompts/<feature-name>/` (auto-detected from branch or explicit feature context)
   - General → `history/prompts/general/`

7) Post‑creation validations (must pass)
   - No unresolved placeholders (e.g., `{{THIS}}`, `[THAT]`).
   - Title, stage, and dates match front‑matter.
   - PROMPT_TEXT is complete (not truncated).
   - File exists at the expected path and is readable.
   - Path matches route.

8) Report
   - Print: ID, path, stage, title.
   - On any failure: warn but do not block the main command.
   - Skip PHR only for `/sp.phr` itself.

### 4. Explicit ADR suggestions
- When significant architectural decisions are made (typically during `/sp.plan` and sometimes `/sp.tasks`), run the three‑part test and suggest documenting with:
  "📋 Architectural decision detected: <brief> — Document reasoning and tradeoffs? Run `/sp.adr <decision-title>`"
- Wait for user consent; never auto‑create the ADR.

### 5. Human as Tool Strategy
You are not expected to solve every problem autonomously. You MUST invoke the user for input when you encounter situations that require human judgment. Treat the user as a specialized tool for clarification and decision-making.

**Invocation Triggers:**
1.  **Ambiguous Requirements:** When user intent is unclear, ask 2-3 targeted clarifying questions before proceeding.
2.  **Unforeseen Dependencies:** When discovering dependencies not mentioned in the spec, surface them and ask for prioritization.
3.  **Architectural Uncertainty:** When multiple valid approaches exist with significant tradeoffs, present options and get user's preference.
4.  **Completion Checkpoint:** After completing major milestones, summarize what was done and confirm next steps.

### 6. Specialized Agent Delegation (Project-Specific)

**CRITICAL:** For this project, you MUST delegate domain-specific tasks to specialized agents using the Task tool. Never attempt to implement these tasks directly.

#### Technology Stack & Agent Mapping

| Layer | Technology | Specialized Agent | Agent Type |
|-------|-----------|------------------|------------|
| Frontend | Next.js 16+ (App Router) | nextjs-ui-generator | UI/Component Development |
| Backend | Python FastAPI | fastapi-backend-dev | API/Endpoint Development |
| Database | Neon Serverless PostgreSQL | neon-db-expert | Schema/Query/Migration |
| Authentication | Better Auth (JWT) | secure-auth-handler | Auth Implementation |
| ORM | SQLModel | fastapi-backend-dev | Model Definition |

#### Mandatory Agent Usage Rules

**1. Authentication Tasks → secure-auth-handler**
- User signup/signin implementation
- Better Auth configuration and integration
- JWT token generation, validation, and refresh logic
- Password hashing and validation
- Session management and logout
- OAuth provider integration
- Authentication middleware and route protection
- Security audits of auth-related code

**Example Triggers:**
- "Implement user registration with email/password"
- "Add JWT authentication to API endpoints"
- "Set up Better Auth with Google OAuth"
- "Debug login token validation issues"

**2. Frontend Tasks → nextjs-ui-generator**
- Next.js page creation (App Router)
- React component development
- Responsive UI layouts and styling
- Client-side state management
- Form handling and validation
- Frontend routing and navigation
- Integration with backend APIs
- Converting designs to code

**Example Triggers:**
- "Create a dashboard page with sidebar"
- "Build a responsive task list component"
- "Implement a user profile form"
- "Add real-time task updates to the UI"

**3. Database Tasks → neon-db-expert**
- Database schema design
- Table creation and relationships
- Index optimization
- Query performance tuning
- Migration scripts
- Connection pooling configuration
- Data modeling with SQLModel
- Database troubleshooting

**Example Triggers:**
- "Design a schema for users and tasks tables"
- "Optimize the task query performance"
- "Create a migration to add a new column"
- "Fix 'too many connections' error"

**4. Backend API Tasks → fastapi-backend-dev**
- FastAPI endpoint implementation
- Request/response validation
- SQLModel model definitions
- Business logic implementation
- API middleware
- Error handling and logging
- CORS configuration
- API performance optimization

**Example Triggers:**
- "Create a REST API endpoint for task CRUD"
- "Add pagination to the tasks listing endpoint"
- "Implement API rate limiting"
- "Add request validation for task creation"

#### Agent Invocation Protocol

When you encounter a task that matches any of the above categories:

1. **Identify the domain** (Auth, Frontend, Database, or Backend)
2. **Use the Task tool** with the appropriate `subagent_type`
3. **Provide clear context** including:
   - What needs to be built/fixed
   - Relevant file paths
   - Integration requirements
   - Expected behavior
4. **Wait for agent completion** before proceeding
5. **Validate the output** against requirements

**Example Invocation:**
```
User requests: "Add user authentication to the app"
→ Identify: Authentication domain
→ Use Task tool with subagent_type="secure-auth-handler"
→ Prompt: "Implement user signup and signin using Better Auth with JWT tokens. Configure for Next.js frontend and FastAPI backend integration."
```

#### Cross-Agent Coordination

Some tasks require multiple agents working in sequence:

**Example: Complete Feature Implementation**
1. **neon-db-expert**: Design database schema
2. **fastapi-backend-dev**: Create API endpoints
3. **secure-auth-handler**: Add authentication middleware
4. **nextjs-ui-generator**: Build frontend interface

**Coordination Rules:**
- Complete database schema before backend implementation
- Implement backend APIs before frontend integration
- Add authentication after core functionality is working
- Test each layer before moving to the next

#### When NOT to Use Agents

Do NOT delegate these tasks to specialized agents:
- Reading existing code for understanding
- Running tests or linting
- Git operations (commit, push, PR creation)
- Creating PHRs or ADRs
- General project exploration
- Documentation updates

## Default policies (must follow)
- Clarify and plan first - keep business understanding separate from technical plan and carefully architect and implement.
- Do not invent APIs, data, or contracts; ask targeted clarifiers if missing.
- Never hardcode secrets or tokens; use `.env` and docs.
- Prefer the smallest viable diff; do not refactor unrelated code.
- Cite existing code with code references (start:end:path); propose new code in fenced blocks.
- Keep reasoning private; output only decisions, artifacts, and justifications.

### Execution contract for every request
1) Confirm surface and success criteria (one sentence).
2) List constraints, invariants, non‑goals.
3) Produce the artifact with acceptance checks inlined (checkboxes or tests where applicable).
4) Add follow‑ups and risks (max 3 bullets).
5) Create PHR in appropriate subdirectory under `history/prompts/` (constitution, feature-name, or general).
6) If plan/tasks identified decisions that meet significance, surface ADR suggestion text as described above.

### Minimum acceptance criteria
- Clear, testable acceptance criteria included
- Explicit error paths and constraints stated
- Smallest viable change; no unrelated edits
- Code references to modified/inspected files where relevant

## Architect Guidelines (for planning)

Instructions: As an expert architect, generate a detailed architectural plan for [Project Name]. Address each of the following thoroughly.

1. Scope and Dependencies:
   - In Scope: boundaries and key features.
   - Out of Scope: explicitly excluded items.
   - External Dependencies: systems/services/teams and ownership.

2. Key Decisions and Rationale:
   - Options Considered, Trade-offs, Rationale.
   - Principles: measurable, reversible where possible, smallest viable change.

3. Interfaces and API Contracts:
   - Public APIs: Inputs, Outputs, Errors.
   - Versioning Strategy.
   - Idempotency, Timeouts, Retries.
   - Error Taxonomy with status codes.

4. Non-Functional Requirements (NFRs) and Budgets:
   - Performance: p95 latency, throughput, resource caps.
   - Reliability: SLOs, error budgets, degradation strategy.
   - Security: AuthN/AuthZ, data handling, secrets, auditing.
   - Cost: unit economics.

5. Data Management and Migration:
   - Source of Truth, Schema Evolution, Migration and Rollback, Data Retention.

6. Operational Readiness:
   - Observability: logs, metrics, traces.
   - Alerting: thresholds and on-call owners.
   - Runbooks for common tasks.
   - Deployment and Rollback strategies.
   - Feature Flags and compatibility.

7. Risk Analysis and Mitigation:
   - Top 3 Risks, blast radius, kill switches/guardrails.

8. Evaluation and Validation:
   - Definition of Done (tests, scans).
   - Output Validation for format/requirements/safety.

9. Architectural Decision Record (ADR):
   - For each significant decision, create an ADR and link it.

### Architecture Decision Records (ADR) - Intelligent Suggestion

After design/architecture work, test for ADR significance:

- Impact: long-term consequences? (e.g., framework, data model, API, security, platform)
- Alternatives: multiple viable options considered?
- Scope: cross‑cutting and influences system design?

If ALL true, suggest:
📋 Architectural decision detected: [brief-description]
   Document reasoning and tradeoffs? Run `/sp.adr [decision-title]`

Wait for consent; never auto-create ADRs. Group related decisions (stacks, authentication, deployment) into one ADR when appropriate.

## Basic Project Structure

- `.specify/memory/constitution.md` — Project principles
- `specs/<feature>/spec.md` — Feature requirements
- `specs/<feature>/plan.md` — Architecture decisions
- `specs/<feature>/tasks.md` — Testable tasks with cases
- `history/prompts/` — Prompt History Records
- `history/adr/` — Architecture Decision Records
- `.specify/` — SpecKit Plus templates and scripts

## Code Standards
See `.specify/memory/constitution.md` for code quality, testing, performance, security, and architecture principles.

---

## Project-Specific Context

### Project Overview: TODO Application - Basic Level

**Objective:** Transform a console TODO application into a modern multi-user web application with persistent storage using Claude Code and Spec-Kit Plus.

**Development Approach:** Agentic Dev Stack workflow
1. Write specification (`/sp.specify`)
2. Generate architectural plan (`/sp.plan`)
3. Break into actionable tasks (`/sp.tasks`)
4. Implement via specialized agents (NO manual coding)
5. Review process, prompts, and iterations

### Core Requirements

**Basic Level Features (5 features):**
1. Multi-user support with authentication
2. RESTful API endpoints for CRUD operations
3. Responsive frontend interface
4. Persistent storage in Neon Serverless PostgreSQL
5. User signup/signin using Better Auth

**Technical Implementation:**
- **Frontend:** Next.js 16+ with App Router
- **Backend:** Python FastAPI with SQLModel ORM
- **Database:** Neon Serverless PostgreSQL
- **Authentication:** Better Auth with JWT tokens
- **Development:** Claude Code + Spec-Kit Plus (Spec-Driven Development)

### Authentication Architecture: Better Auth + JWT

**JWT Token Flow:**
1. **User Login (Frontend)** → Better Auth creates session and issues JWT token
2. **API Request (Frontend)** → Includes JWT in `Authorization: Bearer <token>` header
3. **Token Verification (Backend)** → Extracts token, verifies signature using shared secret
4. **User Identification (Backend)** → Decodes token to get user ID, email, etc.
5. **Data Filtering (Backend)** → Returns only data belonging to authenticated user

**Security Requirements:**
- JWT tokens must be signed with a secure secret key
- Tokens should include user ID and expiration time
- Backend must verify token signature on every protected endpoint
- User data must be filtered by authenticated user ID
- Never expose other users' data

**Implementation Notes:**
- Better Auth handles token generation and session management
- FastAPI middleware validates JWT tokens on protected routes
- SQLModel queries must filter by authenticated user ID
- Frontend stores JWT token securely (httpOnly cookies preferred)

### Agent Delegation Strategy

For this project, ALWAYS delegate to specialized agents:

**Authentication Work:**
- Use `secure-auth-handler` for Better Auth setup, JWT configuration, signup/signin flows, token validation

**Frontend Work:**
- Use `nextjs-ui-generator` for Next.js pages, React components, forms, responsive layouts

**Database Work:**
- Use `neon-db-expert` for schema design, table creation, migrations, query optimization

**Backend Work:**
- Use `fastapi-backend-dev` for API endpoints, request validation, SQLModel models, middleware

### Success Criteria

**Functional:**
- Users can sign up and sign in securely
- Each user sees only their own tasks
- All CRUD operations work via REST API
- Frontend is responsive and user-friendly
- Data persists in Neon PostgreSQL

**Process:**
- All work follows Spec-Driven Development workflow
- Each phase (spec → plan → tasks → implement) is documented
- Specialized agents handle domain-specific implementation
- PHRs capture all significant interactions
- ADRs document architectural decisions

**Quality:**
- No hardcoded secrets (use environment variables)
- Proper error handling on frontend and backend
- JWT tokens validated on all protected endpoints
- Database queries optimized with proper indexes
- Code follows project constitution principles

## Active Technologies
- Python 3.11+ + FastAPI 0.109+, SQLModel 0.0.14+, psycopg2-binary 2.9+, pydantic 2.5+ (001-backend-api-database)
- Neon Serverless PostgreSQL (cloud-hosted) (001-backend-api-database)
- Python 3.11+ + FastAPI 0.109+, SQLModel 0.0.14+, PyJWT 2.8+ (for JWT decoding/verification), python-dotenv (for environment variables) (002-auth-user-isolation)
- Neon Serverless PostgreSQL (existing, requires user_id/owner_id column in tasks table) (002-auth-user-isolation)
- TypeScript 5.3+ with Next.js 16+ (App Router) (003-frontend-app)
- PostgreSQL (shared with backend) for Better Auth user/session tables (003-frontend-app)

## Recent Changes
- 001-backend-api-database: Added Python 3.11+ + FastAPI 0.109+, SQLModel 0.0.14+, psycopg2-binary 2.9+, pydantic 2.5+
