# Data Model: Frontend Application & User Experience

**Feature**: Frontend Application & User Experience (003-frontend-app)
**Date**: 2026-02-01
**Purpose**: Define frontend TypeScript types, Zod validation schemas, and client-side data structures

## Overview

This document defines all data structures used in the Next.js frontend application, including:
- TypeScript interfaces for API entities
- Zod schemas for form validation
- Client-side state types
- API request/response types
- UI state management types

## Core Entities

### Entity: Task

#### Overview

The Task entity represents a todo item displayed in the frontend. It mirrors the backend Task model but includes additional client-side properties for UI state management.

#### TypeScript Interface

```typescript
// types/task.ts
export interface Task {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  owner_id: string;
  created_at: string; // ISO 8601 datetime string
  updated_at: string; // ISO 8601 datetime string
}
```

#### Field Descriptions

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | number | No | Unique identifier assigned by backend |
| title | string | No | Task title (1-500 characters) |
| description | string \| null | Yes | Optional detailed description (max 2000 characters) |
| completed | boolean | No | Completion status (true = done, false = active) |
| owner_id | string | No | User ID of task owner (from JWT token) |
| created_at | string | No | ISO 8601 timestamp when task was created |
| updated_at | string | No | ISO 8601 timestamp when task was last modified |

#### Client-Side Extended Type

```typescript
// types/task.ts
export interface TaskWithUIState extends Task {
  // UI-only properties (not persisted to backend)
  isLoading?: boolean;      // True when operation in progress
  isOptimistic?: boolean;   // True for optimistic UI updates
  error?: string;           // Error message if operation failed
}
```

### Entity: User Session

#### Overview

The User Session entity represents an authenticated user's session information. Managed by Better Auth and accessed via hooks/API.

#### TypeScript Interface

```typescript
// types/auth.ts
export interface User {
  id: string;           // Unique user identifier
  email: string;        // User's email address
  name?: string;        // Optional display name
  createdAt: Date;      // When account was created
}

export interface Session {
  user: User;
  token: string;        // JWT token (only available server-side)
  expiresAt: Date;      // Token expiration time
}

export interface AuthState {
  session: Session | null;
  isLoading: boolean;
  error: string | null;
}
```

## Form Data Structures

### Task Creation Form

#### Form Data Type

```typescript
// types/forms.ts
export interface TaskCreateFormData {
  title: string;
  description: string;
}
```

#### Zod Validation Schema

```typescript
// lib/validations/task.ts
import { z } from "zod";

export const taskCreateSchema = z.object({
  title: z
    .string()
    .min(1, "Title is required")
    .max(500, "Title must be 500 characters or less")
    .trim()
    .refine((val) => val.length > 0, {
      message: "Title cannot be only whitespace",
    }),
  description: z
    .string()
    .max(2000, "Description must be 2000 characters or less")
    .optional()
    .transform((val) => val || ""), // Convert undefined to empty string
});

export type TaskCreateInput = z.infer<typeof taskCreateSchema>;
```

#### Validation Rules

**Title Validation**:
- MUST NOT be empty after trimming
- MUST be between 1-500 characters
- Leading/trailing whitespace automatically trimmed
- Error message: "Title is required" or "Title must be 500 characters or less"

**Description Validation**:
- OPTIONAL field
- MUST NOT exceed 2000 characters when provided
- Empty string converted to null before API submission
- Error message: "Description must be 2000 characters or less"

### Task Update Form

#### Form Data Type

```typescript
// types/forms.ts
export interface TaskUpdateFormData {
  title?: string;
  description?: string;
}
```

#### Zod Validation Schema

```typescript
// lib/validations/task.ts
export const taskUpdateSchema = z.object({
  title: z
    .string()
    .min(1, "Title is required")
    .max(500, "Title must be 500 characters or less")
    .trim()
    .refine((val) => val.length > 0, {
      message: "Title cannot be only whitespace",
    })
    .optional(),
  description: z
    .string()
    .max(2000, "Description must be 2000 characters or less")
    .optional(),
});

export type TaskUpdateInput = z.infer<typeof taskUpdateSchema>;
```

### Authentication Forms

#### Sign Up Form

```typescript
// types/forms.ts
export interface SignUpFormData {
  email: string;
  password: string;
  confirmPassword: string;
}
```

```typescript
// lib/validations/auth.ts
import { z } from "zod";

export const signUpSchema = z
  .object({
    email: z
      .string()
      .min(1, "Email is required")
      .email("Invalid email address"),
    password: z
      .string()
      .min(8, "Password must be at least 8 characters")
      .max(100, "Password must be 100 characters or less")
      .regex(
        /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/,
        "Password must contain at least one uppercase letter, one lowercase letter, and one number"
      ),
    confirmPassword: z.string(),
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: "Passwords do not match",
    path: ["confirmPassword"],
  });

export type SignUpInput = z.infer<typeof signUpSchema>;
```

#### Sign In Form

```typescript
// types/forms.ts
export interface SignInFormData {
  email: string;
  password: string;
}
```

```typescript
// lib/validations/auth.ts
export const signInSchema = z.object({
  email: z
    .string()
    .min(1, "Email is required")
    .email("Invalid email address"),
  password: z
    .string()
    .min(1, "Password is required"),
});

export type SignInInput = z.infer<typeof signInSchema>;
```

## API Request/Response Types

### Task API Types

```typescript
// types/api.ts

// Request types
export interface CreateTaskRequest {
  title: string;
  description?: string;
}

export interface UpdateTaskRequest {
  title?: string;
  description?: string;
}

// Response types
export interface TaskResponse {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  owner_id: string;
  created_at: string;
  updated_at: string;
}

export type TaskListResponse = TaskResponse[];

// Error response from backend
export interface APIErrorDetail {
  loc: string[];
  msg: string;
  type: string;
}

export interface APIErrorResponse {
  detail: string | APIErrorDetail[];
}
```

### Authentication API Types

```typescript
// types/api.ts

export interface SignUpRequest {
  email: string;
  password: string;
}

export interface SignInRequest {
  email: string;
  password: string;
}

export interface AuthResponse {
  user: {
    id: string;
    email: string;
    name?: string;
  };
  session: {
    token: string;
    expiresAt: string;
  };
}
```

## UI State Types

### Task List State

```typescript
// types/ui-state.ts
export interface TaskListState {
  tasks: Task[];
  isLoading: boolean;
  error: string | null;
  filter: TaskFilter;
  sortBy: TaskSortOption;
}

export type TaskFilter = "all" | "active" | "completed";

export type TaskSortOption = "created_asc" | "created_desc" | "title_asc" | "title_desc";
```

### Task Form State

```typescript
// types/ui-state.ts
export interface TaskFormState {
  mode: "create" | "edit";
  isSubmitting: boolean;
  error: string | null;
  validationErrors: Record<string, string>;
}
```

### Global UI State

```typescript
// types/ui-state.ts
export interface GlobalUIState {
  isSidebarOpen: boolean;
  theme: "light" | "dark" | "system";
  notifications: Notification[];
}

export interface Notification {
  id: string;
  type: "success" | "error" | "info" | "warning";
  message: string;
  duration?: number; // Auto-dismiss after N milliseconds
}
```

## Form Hook Types

### React Hook Form Integration

```typescript
// types/forms.ts
import { UseFormReturn } from "react-hook-form";

export type TaskCreateForm = UseFormReturn<TaskCreateFormData>;
export type TaskUpdateForm = UseFormReturn<TaskUpdateFormData>;
export type SignUpForm = UseFormReturn<SignUpFormData>;
export type SignInForm = UseFormReturn<SignInFormData>;
```

## Utility Types

### API Client Types

```typescript
// types/api-client.ts
export interface APIClientConfig {
  baseURL: string;
  timeout?: number;
  headers?: Record<string, string>;
}

export interface APIResponse<T> {
  data: T;
  status: number;
  headers: Headers;
}

export class APIError extends Error {
  constructor(
    public status: number,
    public message: string,
    public details?: any
  ) {
    super(message);
    this.name = "APIError";
  }
}
```

### Pagination Types (Future)

```typescript
// types/pagination.ts
export interface PaginationParams {
  page: number;
  pageSize: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}
```

## Type Guards

### Runtime Type Checking

```typescript
// lib/type-guards.ts

export function isTask(value: unknown): value is Task {
  return (
    typeof value === "object" &&
    value !== null &&
    "id" in value &&
    typeof (value as any).id === "number" &&
    "title" in value &&
    typeof (value as any).title === "string" &&
    "completed" in value &&
    typeof (value as any).completed === "boolean"
  );
}

export function isAPIError(error: unknown): error is APIError {
  return error instanceof APIError;
}

export function isValidationError(error: unknown): error is z.ZodError {
  return error instanceof z.ZodError;
}
```

## Validation Helpers

### Form Validation Utilities

```typescript
// lib/validation-helpers.ts
import { z } from "zod";

export function getValidationErrors(error: z.ZodError): Record<string, string> {
  const errors: Record<string, string> = {};

  error.errors.forEach((err) => {
    const path = err.path.join(".");
    errors[path] = err.message;
  });

  return errors;
}

export function validateField<T>(
  schema: z.ZodSchema<T>,
  fieldName: string,
  value: any
): string | null {
  try {
    schema.parse({ [fieldName]: value });
    return null;
  } catch (error) {
    if (error instanceof z.ZodError) {
      const fieldError = error.errors.find((err) =>
        err.path.includes(fieldName)
      );
      return fieldError?.message || null;
    }
    return null;
  }
}
```

## Data Transformation

### API to UI Transformations

```typescript
// lib/transformers.ts

export function transformTaskResponse(response: TaskResponse): Task {
  return {
    id: response.id,
    title: response.title,
    description: response.description,
    completed: response.completed,
    owner_id: response.owner_id,
    created_at: response.created_at,
    updated_at: response.updated_at,
  };
}

export function transformTaskListResponse(response: TaskListResponse): Task[] {
  return response.map(transformTaskResponse);
}

export function transformTaskCreateInput(input: TaskCreateInput): CreateTaskRequest {
  return {
    title: input.title,
    description: input.description || undefined,
  };
}

export function transformTaskUpdateInput(input: TaskUpdateInput): UpdateTaskRequest {
  const request: UpdateTaskRequest = {};

  if (input.title !== undefined) {
    request.title = input.title;
  }

  if (input.description !== undefined) {
    request.description = input.description || undefined;
  }

  return request;
}
```

### Date Formatting

```typescript
// lib/date-utils.ts

export function formatTaskDate(isoString: string): string {
  const date = new Date(isoString);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / 60000);
  const diffHours = Math.floor(diffMs / 3600000);
  const diffDays = Math.floor(diffMs / 86400000);

  if (diffMins < 1) return "Just now";
  if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? "s" : ""} ago`;
  if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? "s" : ""} ago`;
  if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? "s" : ""} ago`;

  return date.toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function formatFullDate(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleString("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}
```

## Constants

### Validation Constants

```typescript
// lib/constants.ts

export const VALIDATION_LIMITS = {
  TASK_TITLE_MIN: 1,
  TASK_TITLE_MAX: 500,
  TASK_DESCRIPTION_MAX: 2000,
  PASSWORD_MIN: 8,
  PASSWORD_MAX: 100,
} as const;

export const ERROR_MESSAGES = {
  NETWORK_ERROR: "Network error. Please check your connection.",
  AUTH_REQUIRED: "Please sign in to continue.",
  ACCESS_DENIED: "You don't have permission to access this resource.",
  NOT_FOUND: "The requested resource was not found.",
  VALIDATION_ERROR: "Please check your input and try again.",
  SERVER_ERROR: "An unexpected error occurred. Please try again later.",
} as const;
```

### UI Constants

```typescript
// lib/constants.ts

export const UI_CONFIG = {
  NOTIFICATION_DURATION: 5000, // 5 seconds
  DEBOUNCE_DELAY: 300, // 300ms for search/filter
  LOADING_DELAY: 500, // Show loading after 500ms
  MAX_TASKS_PER_PAGE: 50,
} as const;
```

## Type Exports

### Centralized Type Exports

```typescript
// types/index.ts

// Core entities
export type { Task, TaskWithUIState } from "./task";
export type { User, Session, AuthState } from "./auth";

// Forms
export type {
  TaskCreateFormData,
  TaskUpdateFormData,
  SignUpFormData,
  SignInFormData,
} from "./forms";

// API
export type {
  CreateTaskRequest,
  UpdateTaskRequest,
  TaskResponse,
  TaskListResponse,
  APIErrorResponse,
  SignUpRequest,
  SignInRequest,
  AuthResponse,
} from "./api";

// UI State
export type {
  TaskListState,
  TaskFormState,
  GlobalUIState,
  Notification,
  TaskFilter,
  TaskSortOption,
} from "./ui-state";

// Validation
export {
  taskCreateSchema,
  taskUpdateSchema,
  signUpSchema,
  signInSchema,
} from "../lib/validations";

// Type guards
export { isTask, isAPIError, isValidationError } from "../lib/type-guards";
```

## Summary

This data model provides:

1. **Type Safety**: All data structures defined with TypeScript interfaces
2. **Validation**: Zod schemas for runtime validation with clear error messages
3. **API Contracts**: Request/response types matching backend API
4. **UI State**: Types for managing client-side application state
5. **Transformers**: Functions to convert between API and UI representations
6. **Type Guards**: Runtime type checking for safe data handling
7. **Constants**: Centralized validation limits and error messages

All types are designed to work seamlessly with:
- Next.js App Router (Server and Client Components)
- React Hook Form (form state management)
- Better Auth (authentication state)
- Zod (validation)
- TypeScript 5.x (strict mode)

The data model ensures type safety throughout the application while maintaining flexibility for future enhancements.
