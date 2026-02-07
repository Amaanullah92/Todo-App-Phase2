---
description: "Task list for Frontend Application & User Experience implementation"
---

# Tasks: Frontend Application & User Experience

**Input**: Design documents from `/specs/003-frontend-app/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, quickstart.md

**Tests**: Tests are NOT included in this task list as they were not explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app structure**: `frontend/` directory at repository root
- All paths relative to `frontend/` directory
- Next.js App Router structure with route groups

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Initialize Next.js 16+ project with TypeScript and App Router in frontend/ directory
- [X] T002 Install core dependencies: next@^16.0.0, react@^19.0.0, react-dom@^19.0.0, typescript@^5.3.0
- [X] T003 [P] Install Better Auth: better-auth@^1.0.0 for authentication
- [X] T004 [P] Install validation libraries: zod@^3.22.0, react-hook-form@^7.49.0, @hookform/resolvers@^3.3.0
- [X] T005 [P] Install Tailwind CSS: tailwindcss@^3.4.0 and configure in frontend/tailwind.config.js
- [X] T006 [P] Configure TypeScript with strict mode in frontend/tsconfig.json
- [X] T007 [P] Create frontend/.env.example with required environment variables (NEXT_PUBLIC_API_URL, NEXT_PUBLIC_APP_URL, BETTER_AUTH_SECRET, DATABASE_URL)
- [X] T008 [P] Create frontend/.gitignore with .env.local, .next/, node_modules/, etc.
- [X] T009 [P] Configure Tailwind CSS in frontend/app/globals.css with base styles
- [X] T010 Create frontend/next.config.js with basic Next.js configuration

**Checkpoint**: Project structure initialized, dependencies installed, configuration files created

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T011 Create TypeScript type definitions for Task entity in frontend/types/task.ts
- [X] T012 [P] Create TypeScript type definitions for User and Session in frontend/types/auth.ts
- [X] T013 [P] Create TypeScript type definitions for form data in frontend/types/forms.ts
- [X] T014 [P] Create TypeScript type definitions for API requests/responses in frontend/types/api.ts
- [X] T015 [P] Create TypeScript type definitions for UI state in frontend/types/ui-state.ts
- [X] T016 [P] Create TypeScript type definitions for API client in frontend/types/api-client.ts
- [X] T017 Create centralized type exports in frontend/types/index.ts
- [X] T018 Create Zod validation schema for task forms in frontend/lib/validations/task.ts
- [X] T019 [P] Create Zod validation schema for auth forms in frontend/lib/validations/auth.ts
- [X] T020 Create environment variable validation with Zod in frontend/lib/env.ts
- [X] T021 Create validation constants in frontend/lib/constants.ts (limits, error messages)
- [X] T022 [P] Create type guards for runtime checking in frontend/lib/type-guards.ts
- [X] T023 [P] Create data transformers for API to UI conversion in frontend/lib/transformers.ts
- [X] T024 [P] Create date formatting utilities in frontend/lib/date-utils.ts
- [X] T025 [P] Create validation helper functions in frontend/lib/validation-helpers.ts
- [X] T026 Create Better Auth server configuration in frontend/lib/auth.ts with PostgreSQL connection
- [X] T027 Create Better Auth client configuration and hooks in frontend/lib/auth-client.ts
- [X] T028 Create centralized API client with JWT attachment in frontend/lib/api-client.ts
- [X] T029 Create task API service with type-safe methods in frontend/services/tasks.ts
- [X] T030 Create Better Auth API routes in frontend/app/api/auth/[...all]/route.ts
- [X] T031 Create route protection middleware in frontend/middleware.ts
- [X] T032 Create root layout with AuthProvider in frontend/app/layout.tsx
- [X] T033 [P] Create reusable Button component in frontend/components/ui/button.tsx
- [X] T034 [P] Create reusable Input component in frontend/components/ui/input.tsx
- [X] T035 [P] Create LoadingSpinner component in frontend/components/ui/loading-spinner.tsx
- [X] T036 [P] Create ErrorMessage component in frontend/components/ui/error-message.tsx
- [X] T037 [P] Create Modal component for confirmations in frontend/components/ui/modal.tsx

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - User Authentication & Session Management (Priority: P1) 🎯 MVP

**Goal**: Enable users to sign up, sign in, maintain persistent sessions, and sign out securely

**Independent Test**: Create a new account, verify successful signin, close browser, reopen, confirm session persists, then sign out

**Functional Requirements**: FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-007, FR-018, FR-019, FR-021, FR-025

### Implementation for User Story 1

- [X] T038 [P] [US1] Create AuthProvider wrapper component in frontend/components/auth/auth-provider.tsx
- [X] T039 [P] [US1] Create SignUpForm component with validation in frontend/components/auth/signup-form.tsx
- [X] T040 [P] [US1] Create SignInForm component with validation in frontend/components/auth/signin-form.tsx
- [X] T041 [P] [US1] Create UserMenu component with sign out in frontend/components/auth/user-menu.tsx
- [X] T042 [US1] Create signup page in frontend/app/(auth)/signup/page.tsx
- [X] T043 [US1] Create signin page in frontend/app/(auth)/signin/page.tsx
- [X] T044 [US1] Create landing page with auth redirect logic in frontend/app/page.tsx
- [X] T045 [P] [US1] Create Header component with UserMenu in frontend/components/layout/header.tsx
- [X] T046 [P] [US1] Create Footer component in frontend/components/layout/footer.tsx
- [X] T047 [US1] Implement session persistence validation in Better Auth configuration
- [X] T048 [US1] Add authentication error handling in SignUpForm and SignInForm components
- [X] T049 [US1] Verify middleware redirects unauthenticated users to signin page
- [X] T050 [US1] Verify middleware redirects authenticated users away from auth pages

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently. Users can sign up, sign in, maintain sessions, and sign out.

---

## Phase 4: User Story 2 - Task List Management (Priority: P2)

**Goal**: Enable authenticated users to view their task list and create new tasks

**Independent Test**: Sign in, view empty task list with empty state message, create a new task, verify it appears in the list

**Functional Requirements**: FR-008, FR-009, FR-014, FR-015, FR-016, FR-017, FR-020, FR-022, FR-023, FR-024

### Implementation for User Story 2

- [X] T051 [P] [US2] Create EmptyState component for zero tasks in frontend/components/tasks/empty-state.tsx
- [X] T052 [P] [US2] Create TaskItem component for individual task display in frontend/components/tasks/task-item.tsx
- [X] T053 [US2] Create TaskList component with loading and error states in frontend/components/tasks/task-list.tsx
- [X] T054 [US2] Create TaskForm component for task creation in frontend/components/tasks/task-form.tsx
- [X] T055 [US2] Create task list page (Server Component) in frontend/app/(protected)/tasks/page.tsx
- [X] T056 [US2] Create new task page with TaskForm in frontend/app/(protected)/tasks/new/page.tsx
- [X] T057 [US2] Implement task list fetching with JWT token in TaskList component
- [X] T058 [US2] Implement task creation with validation in TaskForm component
- [X] T059 [US2] Add loading indicators for task list fetch operations
- [X] T060 [US2] Add empty state display when task list is empty
- [X] T061 [US2] Add error message display for failed task operations
- [X] T062 [US2] Verify task list shows only authenticated user's tasks
- [X] T063 [US2] Add responsive layout for mobile (320px) and desktop (1920px) screens

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently. Users can authenticate and manage their task list.

---

## Phase 5: User Story 3 - Task Operations & Details (Priority: P3)

**Goal**: Enable users to view task details, edit tasks, toggle completion, and delete tasks

**Independent Test**: Sign in, create a task, view details, edit title/description, toggle completion, delete with confirmation

**Functional Requirements**: FR-010, FR-011, FR-012, FR-013, FR-014, FR-016, FR-017, FR-020, FR-022, FR-023

### Implementation for User Story 3

- [X] T064 [P] [US3] Create TaskDetail component for viewing task details in frontend/components/tasks/task-detail.tsx
- [X] T065 [US3] Create task detail/edit page in frontend/app/(protected)/tasks/[id]/page.tsx
- [X] T066 [US3] Implement task detail fetching with JWT token in TaskDetail component
- [X] T067 [US3] Implement task edit functionality in TaskForm component (reuse from US2)
- [X] T068 [US3] Implement task completion toggle in TaskItem component
- [X] T069 [US3] Implement task deletion with confirmation modal
- [X] T070 [US3] Add loading states for task update operations
- [X] T071 [US3] Add error handling for failed update/delete operations
- [X] T072 [US3] Add visual feedback for completed tasks (strikethrough styling)
- [X] T073 [US3] Verify UI updates reflect backend state after each operation
- [X] T074 [US3] Add confirmation dialog before task deletion using Modal component

**Checkpoint**: All user stories should now be independently functional. Complete CRUD operations available for tasks.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final quality assurance

- [X] T075 [P] Add responsive navigation menu for mobile devices
- [X] T076 [P] Implement loading skeletons for better perceived performance
- [X] T077 [P] Add keyboard navigation support throughout application
- [X] T078 [P] Add ARIA labels and accessibility attributes to all interactive elements
- [X] T079 [P] Optimize Tailwind CSS with purge configuration for production
- [X] T080 [P] Add hover and focus states to all interactive elements
- [X] T081 [P] Implement visual feedback for success/error states across all forms
- [X] T082 Verify session expiration handling with re-authentication prompts
- [X] T083 Verify CORS configuration allows frontend origin on backend
- [X] T084 Verify no JWT tokens or passwords logged to browser console
- [X] T085 Run Lighthouse audit and address accessibility issues (target score > 90)
- [X] T086 Verify responsive design on screen sizes 320px to 1920px
- [X] T087 Verify all API requests include Authorization header with JWT token
- [X] T088 Verify loading states display for operations > 500ms
- [X] T089 Verify error messages display within 1 second of failed operations
- [X] T090 Run quickstart.md validation procedures to verify all acceptance criteria

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Requires US1 for authentication but independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Requires US1 for authentication and US2 for task creation but independently testable

### Within Each User Story

- Components marked [P] can be built in parallel (different files)
- Pages depend on their components being complete
- Integration tasks depend on core implementation
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Components within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all components for User Story 1 together:
Task: "Create AuthProvider wrapper component in frontend/components/auth/auth-provider.tsx"
Task: "Create SignUpForm component with validation in frontend/components/auth/signup-form.tsx"
Task: "Create SignInForm component with validation in frontend/components/auth/signin-form.tsx"
Task: "Create UserMenu component with sign out in frontend/components/auth/user-menu.tsx"
Task: "Create Header component with UserMenu in frontend/components/layout/header.tsx"
Task: "Create Footer component in frontend/components/layout/footer.tsx"
```

---

## Parallel Example: User Story 2

```bash
# Launch all components for User Story 2 together:
Task: "Create EmptyState component for zero tasks in frontend/components/tasks/empty-state.tsx"
Task: "Create TaskItem component for individual task display in frontend/components/tasks/task-item.tsx"
```

---

## Parallel Example: Foundational Phase

```bash
# Launch all type definitions together:
Task: "Create TypeScript type definitions for User and Session in frontend/types/auth.ts"
Task: "Create TypeScript type definitions for form data in frontend/types/forms.ts"
Task: "Create TypeScript type definitions for API requests/responses in frontend/types/api.ts"
Task: "Create TypeScript type definitions for UI state in frontend/types/ui-state.ts"
Task: "Create TypeScript type definitions for API client in frontend/types/api-client.ts"

# Launch all utility functions together:
Task: "Create type guards for runtime checking in frontend/lib/type-guards.ts"
Task: "Create data transformers for API to UI conversion in frontend/lib/transformers.ts"
Task: "Create date formatting utilities in frontend/lib/date-utils.ts"
Task: "Create validation helper functions in frontend/lib/validation-helpers.ts"

# Launch all UI components together:
Task: "Create reusable Button component in frontend/components/ui/button.tsx"
Task: "Create reusable Input component in frontend/components/ui/input.tsx"
Task: "Create LoadingSpinner component in frontend/components/ui/loading-spinner.tsx"
Task: "Create ErrorMessage component in frontend/components/ui/error-message.tsx"
Task: "Create Modal component for confirmations in frontend/components/ui/modal.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

**MVP Deliverable**: Users can sign up, sign in, maintain sessions, and sign out. This is the foundation for all other features.

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo (Task list management)
4. Add User Story 3 → Test independently → Deploy/Demo (Full CRUD operations)
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Authentication)
   - Developer B: User Story 2 (Task List Management)
   - Developer C: User Story 3 (Task Operations)
3. Stories complete and integrate independently

---

## Task Summary

**Total Tasks**: 90 tasks
- **Phase 1 (Setup)**: 10 tasks
- **Phase 2 (Foundational)**: 27 tasks (CRITICAL - blocks all stories)
- **Phase 3 (US1 - Authentication)**: 13 tasks
- **Phase 4 (US2 - Task List)**: 13 tasks
- **Phase 5 (US3 - Task Operations)**: 11 tasks
- **Phase 6 (Polish)**: 16 tasks

**Parallel Opportunities**: 45 tasks marked [P] can run in parallel within their phase

**User Story Breakdown**:
- US1 (Authentication): 13 tasks → MVP deliverable
- US2 (Task List Management): 13 tasks → Core value proposition
- US3 (Task Operations): 11 tasks → Complete CRUD functionality

---

## Notes

- [P] tasks = different files, no dependencies within phase
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- All tasks follow strict checklist format: `- [ ] [TaskID] [P?] [Story?] Description with file path`
- Tests are NOT included as they were not explicitly requested in the specification
- Backend API must be running and accessible for integration testing
- Environment variables must be configured before starting implementation
