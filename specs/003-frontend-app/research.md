# Research: Frontend Application & User Experience

**Feature**: 003-frontend-app
**Date**: 2026-02-01
**Purpose**: Document technical research, decisions, and best practices for implementing a Next.js 16+ App Router frontend with Better Auth integration

## Research Areas

### 1. Better Auth Integration with Next.js 16+ App Router

**Decision**: Use Better Auth with httpOnly cookies for session management in Next.js App Router

**Rationale**:
- Better Auth is designed specifically for modern Next.js applications
- httpOnly cookies provide XSS protection (tokens not accessible via JavaScript)
- App Router's Server Components enable secure server-side session validation
- Automatic CSRF protection with SameSite cookie attributes
- Seamless integration with Next.js middleware for route protection
- Supports both Server and Client Components with appropriate patterns

**Alternatives Considered**:
- **NextAuth.js**: More mature but heavier, complex configuration, not optimized for App Router
- **Clerk**: Third-party service with vendor lock-in, additional costs
- **Auth0**: Enterprise-focused, overkill for basic authentication needs
- **localStorage + JWT**: Vulnerable to XSS attacks, not recommended for production
- **Better Auth chosen for**: Modern App Router support, security best practices, lightweight, self-hosted

**Implementation Pattern**:

```typescript
// lib/auth.ts - Better Auth configuration
import { betterAuth } from "better-auth";
import { nextCookies } from "better-auth/next";

export const auth = betterAuth({
  database: {
    // Better Auth manages its own user table
    provider: "postgresql",
    url: process.env.DATABASE_URL,
  },
  emailAndPassword: {
    enabled: true,
    requireEmailVerification: false, // Simplified for MVP
  },
  session: {
    cookieCache: {
      enabled: true,
      maxAge: 60 * 60 * 24 * 7, // 7 days
    },
  },
  secret: process.env.BETTER_AUTH_SECRET,
  plugins: [nextCookies()],
});

// Export types for use throughout the app
export type Session = typeof auth.$Infer.Session;
```

```typescript
// app/api/auth/[...all]/route.ts - Auth API routes
import { auth } from "@/lib/auth";
import { toNextJsHandler } from "better-auth/next-js";

export const { GET, POST } = toNextJsHandler(auth);
```

**Session Validation Patterns**:

```typescript
// Server Component - Direct session access
import { auth } from "@/lib/auth";
import { headers } from "next/headers";

export default async function DashboardPage() {
  const session = await auth.api.getSession({
    headers: await headers(),
  });

  if (!session) {
    redirect("/signin");
  }

  return <div>Welcome {session.user.email}</div>;
}
```

```typescript
// Client Component - Use Better Auth React hooks
"use client";
import { useSession } from "@/lib/auth-client";

export function UserProfile() {
  const { data: session, isPending } = useSession();

  if (isPending) return <div>Loading...</div>;
  if (!session) return <div>Not authenticated</div>;

  return <div>Welcome {session.user.email}</div>;
}
```

**Protected Route Pattern**:

```typescript
// middleware.ts - Route protection at edge
import { auth } from "@/lib/auth";
import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

export async function middleware(request: NextRequest) {
  const session = await auth.api.getSession({
    headers: request.headers,
  });

  const isAuthPage = request.nextUrl.pathname.startsWith("/signin") ||
                     request.nextUrl.pathname.startsWith("/signup");
  const isProtectedPage = request.nextUrl.pathname.startsWith("/tasks");

  // Redirect authenticated users away from auth pages
  if (session && isAuthPage) {
    return NextResponse.redirect(new URL("/tasks", request.url));
  }

  // Redirect unauthenticated users to signin
  if (!session && isProtectedPage) {
    return NextResponse.redirect(new URL("/signin", request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico).*)"],
};
```

**Key Considerations**:
- httpOnly cookies prevent XSS attacks (most secure option)
- Session validation happens on server (no client-side token exposure)
- Middleware runs at edge for fast route protection
- Better Auth handles token refresh automatically
- CSRF protection via SameSite=Lax cookie attribute

### 2. API Client Architecture

**Decision**: Create a centralized API client with automatic JWT token attachment and error handling

**Rationale**:
- Single source of truth for API communication
- Automatic token attachment eliminates manual header management
- Centralized error handling for consistent UX
- Type-safe with TypeScript interfaces
- Easy to mock for testing
- Supports both Server and Client Components

**Alternatives Considered**:
- **Direct fetch calls**: Code duplication, inconsistent error handling
- **Axios**: Additional dependency, not optimized for Next.js
- **SWR/React Query**: Good for caching but still need base client
- **tRPC**: Requires backend changes, overkill for REST API
- **Custom fetch wrapper chosen for**: Simplicity, Next.js native, no extra dependencies

**Implementation Pattern**:

```typescript
// lib/api-client.ts - Centralized API client
import { auth } from "@/lib/auth-client";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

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

async function getAuthToken(): Promise<string | null> {
  try {
    const session = await auth.getSession();
    return session?.session?.token || null;
  } catch {
    return null;
  }
}

export async function apiClient<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = await getAuthToken();

  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  // Attach JWT token if available
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const url = `${API_BASE_URL}${endpoint}`;

  try {
    const response = await fetch(url, {
      ...options,
      headers,
    });

    // Handle different status codes
    if (response.status === 401) {
      // Token expired or invalid - trigger re-authentication
      throw new APIError(401, "Authentication required");
    }

    if (response.status === 403) {
      throw new APIError(403, "Access denied");
    }

    if (response.status === 404) {
      throw new APIError(404, "Resource not found");
    }

    if (response.status === 422) {
      const errorData = await response.json();
      throw new APIError(422, "Validation error", errorData);
    }

    if (!response.ok) {
      throw new APIError(
        response.status,
        `Request failed: ${response.statusText}`
      );
    }

    // Handle 204 No Content (DELETE success)
    if (response.status === 204) {
      return null as T;
    }

    return await response.json();
  } catch (error) {
    if (error instanceof APIError) {
      throw error;
    }
    // Network errors, timeouts, etc.
    throw new APIError(0, "Network error", error);
  }
}

// Convenience methods
export const api = {
  get: <T>(endpoint: string) => apiClient<T>(endpoint, { method: "GET" }),

  post: <T>(endpoint: string, data: any) =>
    apiClient<T>(endpoint, {
      method: "POST",
      body: JSON.stringify(data),
    }),

  put: <T>(endpoint: string, data: any) =>
    apiClient<T>(endpoint, {
      method: "PUT",
      body: JSON.stringify(data),
    }),

  patch: <T>(endpoint: string, data?: any) =>
    apiClient<T>(endpoint, {
      method: "PATCH",
      body: data ? JSON.stringify(data) : undefined,
    }),

  delete: <T>(endpoint: string) =>
    apiClient<T>(endpoint, { method: "DELETE" }),
};
```

**Usage Examples**:

```typescript
// services/tasks.ts - Type-safe task service
import { api } from "@/lib/api-client";

export interface Task {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateTaskInput {
  title: string;
  description?: string;
}

export const taskService = {
  list: () => api.get<Task[]>("/api/tasks"),

  get: (id: number) => api.get<Task>(`/api/tasks/${id}`),

  create: (data: CreateTaskInput) => api.post<Task>("/api/tasks", data),

  update: (id: number, data: Partial<CreateTaskInput>) =>
    api.put<Task>(`/api/tasks/${id}`, data),

  toggleComplete: (id: number) =>
    api.patch<Task>(`/api/tasks/${id}/complete`),

  delete: (id: number) => api.delete(`/api/tasks/${id}`),
};
```

**Error Handling in Components**:

```typescript
"use client";
import { taskService } from "@/services/tasks";
import { APIError } from "@/lib/api-client";
import { useState } from "react";

export function TaskList() {
  const [error, setError] = useState<string | null>(null);

  async function handleCreateTask(title: string) {
    try {
      await taskService.create({ title });
      setError(null);
      // Refresh list...
    } catch (err) {
      if (err instanceof APIError) {
        if (err.status === 401) {
          setError("Please sign in again");
          // Redirect to signin...
        } else if (err.status === 422) {
          setError("Invalid task data");
        } else {
          setError("Failed to create task");
        }
      } else {
        setError("Network error");
      }
    }
  }

  return (
    <div>
      {error && <div className="error">{error}</div>}
      {/* Task list UI... */}
    </div>
  );
}
```

**Key Considerations**:
- Token automatically attached to all requests
- Consistent error handling across the app
- Type-safe with TypeScript interfaces
- Easy to add request/response interceptors
- Supports both client and server-side usage
- Network errors handled gracefully

### 3. State Management for Authentication

**Decision**: Use Better Auth React hooks with React Context for client-side auth state

**Rationale**:
- Better Auth provides built-in React hooks optimized for Next.js
- React Context sufficient for auth state (no need for Redux/Zustand)
- Server Components can access session directly (no client state needed)
- Automatic session synchronization across tabs
- Minimal boilerplate and learning curve
- Type-safe with TypeScript

**Alternatives Considered**:
- **Redux**: Overkill for auth-only state, adds complexity
- **Zustand**: Lightweight but unnecessary with Better Auth hooks
- **Jotai/Recoil**: Atomic state not needed for auth
- **React Context only**: Would require manual session management
- **Better Auth hooks chosen for**: Built-in session management, automatic sync, Next.js optimization

**Implementation Pattern**:

```typescript
// lib/auth-client.ts - Client-side auth configuration
"use client";
import { createAuthClient } from "better-auth/react";

export const authClient = createAuthClient({
  baseURL: process.env.NEXT_PUBLIC_APP_URL || "http://localhost:3000",
});

export const {
  useSession,
  signIn,
  signUp,
  signOut,
} = authClient;
```

```typescript
// components/auth-provider.tsx - Optional: Wrap app for global auth context
"use client";
import { SessionProvider } from "better-auth/react";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  return <SessionProvider>{children}</SessionProvider>;
}
```

```typescript
// app/layout.tsx - Root layout with auth provider
import { AuthProvider } from "@/components/auth-provider";

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
```

**Client Component Usage**:

```typescript
"use client";
import { useSession, signOut } from "@/lib/auth-client";
import { useRouter } from "next/navigation";

export function UserMenu() {
  const { data: session, isPending } = useSession();
  const router = useRouter();

  async function handleSignOut() {
    await signOut();
    router.push("/signin");
  }

  if (isPending) {
    return <div>Loading...</div>;
  }

  if (!session) {
    return <a href="/signin">Sign In</a>;
  }

  return (
    <div>
      <span>{session.user.email}</span>
      <button onClick={handleSignOut}>Sign Out</button>
    </div>
  );
}
```

**Server Component Pattern**:

```typescript
// Server Components access session directly (no hooks needed)
import { auth } from "@/lib/auth";
import { headers } from "next/headers";
import { redirect } from "next/navigation";

export default async function TasksPage() {
  const session = await auth.api.getSession({
    headers: await headers(),
  });

  if (!session) {
    redirect("/signin");
  }

  // Fetch data server-side with session
  const tasks = await fetchTasksForUser(session.user.id);

  return <TaskList initialTasks={tasks} />;
}
```

**Session Persistence**:
- Better Auth automatically persists sessions via httpOnly cookies
- Sessions survive page reloads and browser restarts
- Automatic token refresh before expiration
- Cross-tab synchronization (sign out in one tab affects all tabs)

**Key Considerations**:
- Use hooks in Client Components only
- Server Components access session directly via auth.api.getSession
- No manual token storage needed (handled by cookies)
- Session state automatically synchronized
- Type-safe with TypeScript

### 4. Frontend-Backend Integration

**Decision**: Use environment variables for API configuration with CORS support

**Rationale**:
- Separates configuration from code
- Supports different environments (dev, staging, prod)
- CORS required for cross-origin requests during development
- Type-safe configuration with validation
- Follows 12-factor app principles

**Environment Configuration**:

```bash
# .env.local (development)
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_URL=http://localhost:3000
BETTER_AUTH_SECRET=your-secret-key-must-match-backend
DATABASE_URL=postgresql://user:pass@host:5432/dbname
```

```bash
# .env.production (production)
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
NEXT_PUBLIC_APP_URL=https://yourdomain.com
BETTER_AUTH_SECRET=production-secret-key
DATABASE_URL=postgresql://user:pass@production-host:5432/dbname
```

**Environment Variable Validation**:

```typescript
// lib/env.ts - Type-safe environment variables
import { z } from "zod";

const envSchema = z.object({
  NEXT_PUBLIC_API_URL: z.string().url(),
  NEXT_PUBLIC_APP_URL: z.string().url(),
  BETTER_AUTH_SECRET: z.string().min(32),
  DATABASE_URL: z.string(),
});

export const env = envSchema.parse({
  NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
  NEXT_PUBLIC_APP_URL: process.env.NEXT_PUBLIC_APP_URL,
  BETTER_AUTH_SECRET: process.env.BETTER_AUTH_SECRET,
  DATABASE_URL: process.env.DATABASE_URL,
});
```

**CORS Configuration (Backend)**:

```python
# backend/main.py - FastAPI CORS setup
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Development
        "https://yourdomain.com",  # Production
    ],
    allow_credentials=True,  # Required for cookies
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
```

**Error Response Normalization**:

```typescript
// lib/error-handler.ts - Normalize backend errors
export interface NormalizedError {
  message: string;
  field?: string;
  code?: string;
}

export function normalizeAPIError(error: any): NormalizedError {
  // FastAPI validation error (422)
  if (error.status === 422 && error.details?.detail) {
    const detail = error.details.detail;
    if (Array.isArray(detail)) {
      // Pydantic validation errors
      return {
        message: detail[0].msg,
        field: detail[0].loc.join("."),
        code: detail[0].type,
      };
    }
  }

  // Generic error
  return {
    message: error.message || "An unexpected error occurred",
  };
}
```

**Request/Response Type Safety**:

```typescript
// types/api.ts - Shared types between frontend and backend
export interface Task {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  owner_id: string;
  created_at: string;
  updated_at: string;
}

export interface CreateTaskRequest {
  title: string;
  description?: string;
}

export interface UpdateTaskRequest {
  title?: string;
  description?: string;
}

export interface ErrorResponse {
  detail: string | Array<{
    loc: string[];
    msg: string;
    type: string;
  }>;
}
```

**Key Considerations**:
- Use NEXT_PUBLIC_ prefix for client-accessible variables
- Validate environment variables at build time
- CORS must allow credentials for cookie-based auth
- Normalize error responses for consistent UX
- Type-safe API contracts prevent runtime errors

## Technology Stack Summary

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Framework | Next.js | 16+ | App Router, Server Components, Middleware |
| Authentication | Better Auth | Latest | Session management, JWT tokens, httpOnly cookies |
| HTTP Client | Native fetch | Built-in | API communication with custom wrapper |
| State Management | React hooks + Context | Built-in | Client-side auth state |
| Validation | Zod | 3.x | Environment variable and form validation |
| Styling | Tailwind CSS | 3.x | Responsive UI styling |
| TypeScript | TypeScript | 5.x | Type safety throughout |

## Security Best Practices

1. **Token Storage**: Use httpOnly cookies (not localStorage) to prevent XSS attacks
2. **CSRF Protection**: SameSite=Lax cookie attribute prevents CSRF
3. **HTTPS**: Mandatory in production for secure cookie transmission
4. **Environment Variables**: Never commit secrets to version control
5. **Input Validation**: Validate on both client (UX) and server (security)
6. **Error Messages**: Don't expose sensitive information in error responses
7. **CORS**: Restrict allowed origins to known domains
8. **Session Expiration**: Implement automatic token refresh and re-authentication prompts

## Performance Optimization

1. **Server Components**: Use for data fetching to reduce client bundle size
2. **Code Splitting**: Automatic with Next.js App Router
3. **Image Optimization**: Use Next.js Image component
4. **Caching**: Leverage Next.js caching for static content
5. **Loading States**: Show immediate feedback for async operations
6. **Error Boundaries**: Prevent entire app crashes from component errors

## Testing Strategy

**Test Layers**:
1. **Unit Tests**: Individual components and utilities (Jest + React Testing Library)
2. **Integration Tests**: API client and auth flows (MSW for API mocking)
3. **E2E Tests**: Full user flows (Playwright or Cypress)

**Testing Tools**:
- `Jest`: Test framework
- `React Testing Library`: Component testing
- `MSW (Mock Service Worker)`: API mocking
- `Playwright`: End-to-end testing

**Sample Test Structure**:

```typescript
// __tests__/components/task-list.test.tsx
import { render, screen, waitFor } from "@testing-library/react";
import { TaskList } from "@/components/task-list";
import { taskService } from "@/services/tasks";

jest.mock("@/services/tasks");

describe("TaskList", () => {
  it("displays tasks when loaded", async () => {
    const mockTasks = [
      { id: 1, title: "Test Task", completed: false },
    ];

    (taskService.list as jest.Mock).mockResolvedValue(mockTasks);

    render(<TaskList />);

    await waitFor(() => {
      expect(screen.getByText("Test Task")).toBeInTheDocument();
    });
  });

  it("shows error message on API failure", async () => {
    (taskService.list as jest.Mock).mockRejectedValue(
      new Error("Network error")
    );

    render(<TaskList />);

    await waitFor(() => {
      expect(screen.getByText(/error/i)).toBeInTheDocument();
    });
  });
});
```

## Dependencies to Add

```json
{
  "dependencies": {
    "next": "^16.0.0",
    "react": "^19.0.0",
    "react-dom": "^19.0.0",
    "better-auth": "^1.0.0",
    "zod": "^3.22.0",
    "tailwindcss": "^3.4.0"
  },
  "devDependencies": {
    "@types/node": "^20.0.0",
    "@types/react": "^19.0.0",
    "typescript": "^5.3.0",
    "jest": "^29.7.0",
    "@testing-library/react": "^14.1.0",
    "@testing-library/jest-dom": "^6.1.0",
    "msw": "^2.0.0",
    "playwright": "^1.40.0"
  }
}
```

## Project Structure

```
frontend/
├── app/
│   ├── (auth)/
│   │   ├── signin/
│   │   │   └── page.tsx
│   │   └── signup/
│   │       └── page.tsx
│   ├── (protected)/
│   │   └── tasks/
│   │       ├── page.tsx
│   │       └── [id]/
│   │           └── page.tsx
│   ├── api/
│   │   └── auth/
│   │       └── [...all]/
│   │           └── route.ts
│   ├── layout.tsx
│   └── page.tsx
├── components/
│   ├── auth-provider.tsx
│   ├── task-list.tsx
│   ├── task-form.tsx
│   └── user-menu.tsx
├── lib/
│   ├── auth.ts
│   ├── auth-client.ts
│   ├── api-client.ts
│   └── env.ts
├── services/
│   └── tasks.ts
├── types/
│   └── api.ts
├── middleware.ts
├── .env.local
└── .env.example
```

## Next Steps

1. Phase 1: Create data-model.md (document frontend data structures)
2. Phase 1: Create quickstart.md (developer setup guide)
3. Phase 2: Generate tasks.md with implementation tasks
4. Phase 2: Delegate implementation to nextjs-ui-generator agent

## References

- Next.js App Router: https://nextjs.org/docs/app
- Better Auth Documentation: https://better-auth.com/docs
- React Server Components: https://react.dev/reference/rsc/server-components
- TypeScript Best Practices: https://www.typescriptlang.org/docs/handbook/
- Tailwind CSS: https://tailwindcss.com/docs
