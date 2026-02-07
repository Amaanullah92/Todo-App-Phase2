# Implementation Plan: Frontend Application & User Experience

**Branch**: `003-frontend-app` | **Date**: 2026-02-01 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-frontend-app/spec.md`

## Summary

Implement a complete Next.js 16+ App Router frontend application with Better Auth integration for secure user authentication and a responsive UI for task management. The frontend will consume the JWT-secured FastAPI backend, providing a seamless multi-user experience with proper session management, route protection, and real-time UI updates.

**Primary Requirement**: Build a production-ready frontend that integrates Better Auth for signup/signin, automatically attaches JWT tokens to all API requests, protects routes via middleware, and provides a responsive task management interface.

**Technical Approach**: Use Next.js App Router with Server Components for data fetching, Better Auth with httpOnly cookies for XSS protection, centralized API client for consistent error handling, and Zod validation for type-safe form handling. All implementation will be delegated to the nextjs-ui-generator agent following the Agentic Dev Stack workflow.

## Technical Context

**Language/Version**: TypeScript 5.3+ with Next.js 16+ (App Router)
**Primary Dependencies**:
- `better-auth` ^1.0.0 (authentication with httpOnly cookies)
- `zod` ^3.22.0 (validation schemas)
- `react-hook-form` ^7.49.0 (form state management)
- `tailwindcss` ^3.4.0 (responsive styling)
- `@hookform/resolvers` ^3.3.0 (Zod integration)

**Storage**: PostgreSQL (shared with backend) for Better Auth user/session tables
**Testing**: Jest 29.7+ (unit tests), React Testing Library 14.1+ (component tests), Playwright 1.40+ (E2E tests), MSW 2.0+ (API mocking)
**Target Platform**: Modern web browsers (Chrome, Firefox, Safari, Edge) with JavaScript enabled
**Project Type**: Web application (Next.js frontend + FastAPI backend)
**Performance Goals**:
- First Contentful Paint (FCP) < 1.5s
- Task operations complete within 2 seconds
- Loading states displayed for operations > 500ms
- Responsive on screen sizes 320px (mobile) to 1920px (desktop)

**Constraints**:
- httpOnly cookies only (no localStorage for tokens)
- HTTPS mandatory in production
- CORS configured for cross-origin requests
- No client-side authorization logic (backend enforces all security)
- Session persistence across browser restarts (24+ hours)

**Scale/Scope**:
- 3 user stories (authentication, task list, task operations)
- 25 functional requirements
- 12 success criteria
- 5 core pages (landing, signup, signin, task list, task detail)
- ~15-20 React components

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### ✅ Spec-First Development (NON-NEGOTIABLE)
- **Status**: PASS
- **Evidence**: Feature specification approved in `spec.md` with 3 user stories, 25 functional requirements, and 12 success criteria
- **Verification**: All implementation work will follow approved spec

### ✅ Deterministic Backend Behavior
- **Status**: PASS
- **Evidence**: Backend API contracts defined in feature 002-auth-user-isolation with documented endpoints, status codes, and response formats
- **Verification**: Frontend will consume documented REST API without assumptions

### ✅ Security-By-Design
- **Status**: PASS
- **Evidence**:
  - Better Auth with httpOnly cookies prevents XSS attacks
  - JWT tokens automatically attached to all API requests
  - Middleware enforces route protection at edge
  - No client-side user ID trust (backend validates all requests)
  - CSRF protection via SameSite cookie attributes
- **Verification**: Security requirements FR-018, FR-019, FR-021 explicitly defined in spec

### ✅ User Isolation (NON-NEGOTIABLE)
- **Status**: PASS
- **Evidence**:
  - Backend enforces user isolation at database query level (from feature 002)
  - Frontend never sends user_id in requests (extracted from JWT by backend)
  - Task list filtered by authenticated user on backend
  - No cross-user data access possible via UI
- **Verification**: User Story 2 acceptance scenario #5 validates multi-user isolation

### ✅ Automation Over Manual Coding
- **Status**: PASS
- **Evidence**: All implementation will be delegated to nextjs-ui-generator specialized agent
- **Verification**: No manual coding permitted; all work generated via Claude Code

### ✅ Traceability
- **Status**: PASS
- **Evidence**:
  - All 25 functional requirements map to user stories
  - All components will reference spec requirements
  - PHRs will capture all implementation decisions
- **Verification**: Task breakdown will include requirement IDs for each task

### Technology Constraints Check

**Frontend**: ✅ Next.js 16+ with App Router (React Server Components and Client Components)
**Backend**: ✅ Python FastAPI (already implemented in feature 002)
**Database**: ✅ Neon Serverless PostgreSQL (shared with backend)
**Authentication**: ✅ Better Auth with JWT tokens
- Shared secret via `BETTER_AUTH_SECRET` environment variable
- JWT passed via `Authorization: Bearer <token>` header
- Backend validates JWT signature and expiry on every protected request

**Code Generation**: ✅ All implementation via nextjs-ui-generator agent (no manual coding)

### Security Constraints Check

**Authentication Requirements**: ✅ PASS
- All API endpoints require valid JWT (enforced by backend)
- JWT passed using `Authorization: Bearer <token>` header
- Backend validates JWT signature and expiry on every request
- User ID from JWT matched against request context by backend
- Requests without valid authentication receive `401 Unauthorized`

**Authorization Requirements**: ✅ PASS
- Task ownership enforced at backend query level (feature 002)
- Database queries filter by authenticated user ID (backend)
- Frontend does NOT trust client-side user IDs
- Cross-user data access attempts return `403 Forbidden` (backend)

**Error Handling**: ✅ PASS
- Correct HTTP status codes: 401, 403, 404, 422, 500
- No internal error details exposed to clients
- Security events logged for audit (backend responsibility)

**Secrets Management**: ✅ PASS
- No hardcoded secrets in code
- All secrets via environment variables (`.env.local`)
- `.env.example` documents required configuration
- `.env.local` in `.gitignore`

### Post-Phase 1 Re-check

**Constitution Compliance**: ✅ ALL GATES PASS

**Research Findings**:
- Better Auth chosen for modern App Router support and httpOnly cookie security
- Centralized API client ensures consistent JWT attachment and error handling
- Server Components used for data fetching to reduce client bundle size
- Zod validation provides runtime type safety for forms and environment variables

**Design Decisions**:
- httpOnly cookies prevent XSS attacks (most secure option)
- Middleware-based route protection runs at edge for performance
- Type-safe API contracts prevent runtime errors
- Responsive design with Tailwind CSS utility classes

**No Constitution Violations**: All design decisions align with project principles.

## Project Structure

### Documentation (this feature)

```text
specs/003-frontend-app/
├── spec.md              # Feature specification (approved)
├── plan.md              # This file (implementation plan)
├── research.md          # Technical research and decisions (22KB)
├── data-model.md        # TypeScript types and validation schemas (16KB)
├── quickstart.md        # Developer setup and testing guide (15KB)
└── tasks.md             # Implementation tasks (generated by /sp.tasks)
```

### Source Code (repository root)

```text
frontend/
├── app/
│   ├── (auth)/                    # Auth route group (unauthenticated)
│   │   ├── signin/
│   │   │   └── page.tsx           # Sign in page
│   │   └── signup/
│   │       └── page.tsx           # Sign up page
│   ├── (protected)/               # Protected route group (authenticated)
│   │   └── tasks/
│   │       ├── page.tsx           # Task list page (Server Component)
│   │       ├── [id]/
│   │       │   └── page.tsx       # Task detail/edit page
│   │       └── new/
│   │           └── page.tsx       # Create task page
│   ├── api/
│   │   └── auth/
│   │       └── [...all]/
│   │           └── route.ts       # Better Auth API routes
│   ├── layout.tsx                 # Root layout with AuthProvider
│   ├── page.tsx                   # Landing page (redirects to signin or tasks)
│   └── globals.css                # Global styles and Tailwind imports
│
├── components/
│   ├── auth/
│   │   ├── auth-provider.tsx      # Better Auth SessionProvider wrapper
│   │   ├── signin-form.tsx        # Sign in form (Client Component)
│   │   ├── signup-form.tsx        # Sign up form (Client Component)
│   │   └── user-menu.tsx          # User menu with sign out (Client Component)
│   ├── tasks/
│   │   ├── task-list.tsx          # Task list display (Client Component)
│   │   ├── task-item.tsx          # Individual task item
│   │   ├── task-form.tsx          # Create/edit task form (Client Component)
│   │   ├── task-detail.tsx        # Task detail view
│   │   └── empty-state.tsx        # Empty task list message
│   ├── ui/
│   │   ├── button.tsx             # Reusable button component
│   │   ├── input.tsx              # Reusable input component
│   │   ├── loading-spinner.tsx    # Loading indicator
│   │   ├── error-message.tsx      # Error display component
│   │   └── modal.tsx              # Modal dialog (for delete confirmation)
│   └── layout/
│       ├── header.tsx             # App header with navigation
│       └── footer.tsx             # App footer
│
├── lib/
│   ├── auth.ts                    # Better Auth server configuration
│   ├── auth-client.ts             # Better Auth client hooks
│   ├── api-client.ts              # Centralized API client with JWT attachment
│   ├── env.ts                     # Environment variable validation (Zod)
│   ├── type-guards.ts             # Runtime type checking utilities
│   ├── validation-helpers.ts      # Form validation utilities
│   ├── transformers.ts            # API to UI data transformations
│   ├── date-utils.ts              # Date formatting utilities
│   └── constants.ts               # Validation limits and error messages
│
├── lib/validations/
│   ├── task.ts                    # Task form Zod schemas
│   └── auth.ts                    # Auth form Zod schemas
│
├── services/
│   └── tasks.ts                   # Task API service (type-safe wrappers)
│
├── types/
│   ├── index.ts                   # Centralized type exports
│   ├── task.ts                    # Task entity types
│   ├── auth.ts                    # Auth entity types
│   ├── forms.ts                   # Form data types
│   ├── api.ts                     # API request/response types
│   ├── ui-state.ts                # UI state management types
│   └── api-client.ts              # API client types
│
├── __tests__/
│   ├── components/
│   │   ├── task-list.test.tsx     # Task list component tests
│   │   ├── task-form.test.tsx     # Task form component tests
│   │   └── signin-form.test.tsx   # Sign in form tests
│   ├── lib/
│   │   ├── api-client.test.ts     # API client tests
│   │   └── transformers.test.ts   # Data transformer tests
│   └── e2e/
│       ├── auth.spec.ts           # E2E auth flow tests
│       ├── tasks.spec.ts          # E2E task management tests
│       └── user-isolation.spec.ts # E2E multi-user isolation tests
│
├── middleware.ts                  # Route protection middleware
├── next.config.js                 # Next.js configuration
├── tailwind.config.js             # Tailwind CSS configuration
├── tsconfig.json                  # TypeScript configuration
├── jest.config.js                 # Jest test configuration
├── playwright.config.ts           # Playwright E2E test configuration
├── package.json                   # Dependencies and scripts
├── .env.example                   # Example environment variables
├── .env.local                     # Local environment variables (gitignored)
└── .gitignore                     # Git ignore rules
```

**Structure Decision**: Web application structure with separate frontend directory. Next.js App Router uses route groups `(auth)` and `(protected)` for logical organization. Server Components used for data fetching in pages, Client Components for interactivity. Middleware handles route protection at edge for performance.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**No violations detected.** All design decisions align with project constitution:
- Spec-first development followed
- Backend API contracts respected
- Security-by-design with httpOnly cookies and JWT validation
- User isolation enforced by backend
- All implementation via nextjs-ui-generator agent
- Full traceability from requirements to implementation

## Implementation Phases

### Phase 0: Research & Planning ✅ COMPLETE

**Deliverables**:
- ✅ `research.md` - Technical research and architectural decisions (22KB)
- ✅ `data-model.md` - TypeScript types and Zod validation schemas (16KB)
- ✅ `quickstart.md` - Developer setup and testing guide (15KB)

**Key Decisions**:
1. **Better Auth with httpOnly cookies** - Most secure option, prevents XSS attacks
2. **Centralized API client** - Consistent JWT attachment and error handling
3. **Server Components for data fetching** - Reduces client bundle size, improves performance
4. **Zod validation** - Runtime type safety for forms and environment variables
5. **Middleware-based route protection** - Runs at edge for fast authentication checks

### Phase 1: Project Setup & Configuration

**Objective**: Initialize Next.js project with all dependencies and configuration files

**Tasks**:
1. Initialize Next.js 16+ project with TypeScript and App Router
2. Install dependencies (Better Auth, Zod, React Hook Form, Tailwind CSS)
3. Configure TypeScript with strict mode
4. Configure Tailwind CSS with responsive breakpoints
5. Set up environment variable validation with Zod
6. Create `.env.example` with required variables
7. Configure Better Auth server and client
8. Set up middleware for route protection
9. Configure Jest for unit tests
10. Configure Playwright for E2E tests

**Acceptance Criteria**:
- `npm run dev` starts development server successfully
- TypeScript compilation passes with no errors
- Environment variables validated on startup
- Better Auth API routes accessible at `/api/auth/*`
- Middleware redirects unauthenticated users to signin

### Phase 2: Authentication Implementation

**Objective**: Implement signup, signin, and session management

**Tasks**:
1. Create Better Auth configuration with PostgreSQL connection
2. Run Better Auth migrations to create user/session tables
3. Implement AuthProvider wrapper component
4. Create signup page with form validation
5. Create signin page with form validation
6. Implement user menu with sign out functionality
7. Add session persistence across page reloads
8. Handle authentication errors (invalid credentials, network failures)
9. Write unit tests for auth forms
10. Write E2E tests for signup/signin flows

**Acceptance Criteria**:
- Users can sign up with email and password
- Users can sign in with existing credentials
- Sessions persist across browser restarts
- Unauthenticated users redirected to signin
- Sign out clears session and redirects to signin
- All auth forms validate input before submission

### Phase 3: API Client & Backend Integration

**Objective**: Create centralized API client with automatic JWT attachment

**Tasks**:
1. Implement API client with fetch wrapper
2. Add automatic JWT token extraction from Better Auth session
3. Implement request/response interceptors
4. Add error handling for 401/403/404/422/500 status codes
5. Create task service with type-safe methods
6. Implement error normalization for consistent UX
7. Add network error handling
8. Write unit tests for API client
9. Write integration tests with MSW for API mocking
10. Document API client usage patterns

**Acceptance Criteria**:
- All API requests include `Authorization: Bearer <token>` header
- 401 errors trigger re-authentication
- 403 errors show "Access denied" message
- 422 errors display validation messages
- Network errors show user-friendly messages
- API client is fully type-safe with TypeScript

### Phase 4: Task Management UI

**Objective**: Implement task list, creation, editing, and deletion

**Tasks**:
1. Create task list page (Server Component with initial data)
2. Implement task list component (Client Component for interactivity)
3. Create task item component with completion toggle
4. Implement task creation form with validation
5. Create task detail/edit page
6. Implement task update functionality
7. Add delete confirmation modal
8. Implement empty state for zero tasks
9. Add loading states for async operations
10. Display error messages for failed operations
11. Write unit tests for task components
12. Write E2E tests for task CRUD operations

**Acceptance Criteria**:
- Users can view all their tasks (and only their tasks)
- Users can create tasks with title and description
- Users can edit task title and description
- Users can toggle task completion status
- Users can delete tasks with confirmation
- Empty state displayed when no tasks exist
- Loading indicators shown during API calls
- Error messages displayed for failed operations

### Phase 5: Responsive Design & UX Polish

**Objective**: Ensure responsive layouts and polished user experience

**Tasks**:
1. Implement responsive layouts with Tailwind CSS
2. Add mobile navigation menu
3. Optimize for screen sizes 320px to 1920px
4. Add visual feedback for user actions (success/error states)
5. Implement loading skeletons for better perceived performance
6. Add keyboard navigation support
7. Ensure accessibility (ARIA labels, focus management)
8. Add dark mode support (optional enhancement)
9. Optimize images and assets
10. Run Lighthouse audit and address issues

**Acceptance Criteria**:
- Application functional on mobile (320px) and desktop (1920px)
- All interactive elements have hover/focus states
- Loading states displayed for operations > 500ms
- Success/error messages clearly communicated
- Keyboard navigation works throughout app
- Lighthouse score > 90 for accessibility

### Phase 6: Testing & Validation

**Objective**: Comprehensive testing and quality assurance

**Tasks**:
1. Write unit tests for all components (target 80% coverage)
2. Write integration tests for API client and services
3. Write E2E tests for all user stories
4. Test multi-user isolation (cross-user data access prevention)
5. Test session persistence across browser restarts
6. Test error handling for all failure scenarios
7. Test responsive design on multiple devices
8. Perform security audit (XSS, CSRF, token exposure)
9. Run performance tests (FCP, LCP, TTI)
10. Document test results and coverage

**Acceptance Criteria**:
- All unit tests pass (80%+ coverage)
- All integration tests pass
- All E2E tests pass
- Multi-user isolation verified (no data leakage)
- Session persistence verified (24+ hours)
- No security vulnerabilities detected
- Performance metrics meet targets (FCP < 1.5s)

## Agent Delegation Strategy

**All implementation work MUST be delegated to specialized agents:**

### nextjs-ui-generator Agent

**Responsibility**: Complete frontend implementation (Phases 1-6)

**Delegation Trigger**: After `/sp.tasks` generates task breakdown

**Context to Provide**:
- Feature specification (`spec.md`)
- Implementation plan (this file)
- Research findings (`research.md`)
- Data model (`data-model.md`)
- Quickstart guide (`quickstart.md`)
- Backend API contracts (from feature 002-auth-user-isolation)

**Expected Deliverables**:
- Complete Next.js application with all pages and components
- Better Auth integration with signup/signin flows
- API client with automatic JWT attachment
- Task management UI with CRUD operations
- Responsive design with Tailwind CSS
- Comprehensive test suite (unit, integration, E2E)

**Success Criteria**:
- All 25 functional requirements implemented
- All 12 success criteria met
- All 3 user stories fully functional
- No manual coding (all generated via agent)
- Full traceability to specification

## Risk Analysis

### Risk 1: Better Auth Configuration Complexity

**Impact**: Medium
**Probability**: Low
**Mitigation**:
- Follow Better Auth documentation closely
- Use research.md implementation patterns
- Test session persistence early
- Verify httpOnly cookie configuration

### Risk 2: CORS Configuration Issues

**Impact**: Medium
**Probability**: Medium
**Mitigation**:
- Document CORS requirements in quickstart.md
- Test cross-origin requests in development
- Verify `allow_credentials: true` on backend
- Ensure frontend origin whitelisted

### Risk 3: JWT Token Expiration Handling

**Impact**: Medium
**Probability**: Medium
**Mitigation**:
- Implement automatic token refresh (Better Auth handles this)
- Add re-authentication prompts for expired tokens
- Test token expiration scenarios
- Document session duration in configuration

### Risk 4: Multi-User Isolation Verification

**Impact**: High (security critical)
**Probability**: Low
**Mitigation**:
- Write comprehensive E2E tests for user isolation
- Test cross-user access attempts
- Verify backend enforces user_id filtering
- Document isolation testing in quickstart.md

## Next Steps

1. ✅ **Phase 0 Complete**: Research, data model, and quickstart guide created
2. **Run `/sp.tasks`**: Generate actionable task breakdown from this plan
3. **Delegate to nextjs-ui-generator**: Provide full context and task list
4. **Monitor Implementation**: Review agent output for spec compliance
5. **Validate Deliverables**: Test against acceptance criteria and success metrics
6. **Create PHRs**: Document all significant implementation decisions
7. **Suggest ADRs**: Identify architecturally significant decisions for documentation

## References

- **Feature Specification**: `spec.md`
- **Research Findings**: `research.md`
- **Data Model**: `data-model.md`
- **Developer Guide**: `quickstart.md`
- **Backend API**: Feature 002-auth-user-isolation
- **Project Constitution**: `.specify/memory/constitution.md`
- **Next.js Documentation**: https://nextjs.org/docs
- **Better Auth Documentation**: https://better-auth.com/docs
