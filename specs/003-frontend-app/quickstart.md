# Quickstart Guide: Frontend Application & User Experience

**Feature**: Frontend Application & User Experience (003-frontend-app)
**Date**: 2026-02-01
**Purpose**: Setup instructions and testing guide for the Next.js frontend application

## Prerequisites

- Node.js 20.x or higher
- npm or yarn package manager
- Access to the FastAPI backend (running on http://localhost:8000)
- PostgreSQL database (for Better Auth user storage)
- Git (for version control)

## Environment Setup

### 1. Clone Repository and Navigate to Frontend

```bash
cd frontend/
```

### 2. Install Dependencies

```bash
# Using npm
npm install

# Or using yarn
yarn install
```

**Key dependencies** (package.json):
```json
{
  "dependencies": {
    "next": "^16.0.0",
    "react": "^19.0.0",
    "react-dom": "^19.0.0",
    "better-auth": "^1.0.0",
    "zod": "^3.22.0",
    "react-hook-form": "^7.49.0",
    "@hookform/resolvers": "^3.3.0",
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

### 3. Configure Environment Variables

Create a `.env.local` file in the frontend directory:

```bash
# Copy example environment file
cp .env.example .env.local

# Edit .env.local with your configuration
```

**.env.local file contents**:
```bash
# Backend API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_URL=http://localhost:3000

# Better Auth Configuration
BETTER_AUTH_SECRET=your-secret-key-must-match-backend-32-chars-min
DATABASE_URL=postgresql://user:password@host:5432/dbname

# Environment
NODE_ENV=development
```

**Important Notes**:
- `NEXT_PUBLIC_*` variables are exposed to the browser
- `BETTER_AUTH_SECRET` must match the backend secret (32+ characters)
- `DATABASE_URL` points to the same PostgreSQL database used by the backend
- Never commit `.env.local` to version control (already in .gitignore)

### 4. Initialize Better Auth Database Tables

Better Auth needs to create its own tables for user management:

```bash
# Run Better Auth migration
npm run auth:migrate

# Or manually via Better Auth CLI
npx better-auth migrate
```

This creates the following tables:
- `users` - User accounts
- `sessions` - Active user sessions
- `verification_tokens` - Email verification tokens (if enabled)

### 5. Verify Backend is Running

Before starting the frontend, ensure the backend API is accessible:

```bash
# Test backend health
curl http://localhost:8000/docs

# Should return the Swagger UI page
```

If the backend is not running, start it first:
```bash
cd ../backend
uvicorn src.api.main:app --reload --port 8000
```

## Running the Application

### Development Server

```bash
# Start Next.js development server
npm run dev

# Or with yarn
yarn dev
```

The application will be available at:
- **Frontend URL**: http://localhost:3000
- **API Routes**: http://localhost:3000/api/*
- **Better Auth Endpoints**: http://localhost:3000/api/auth/*

### Production Build

```bash
# Build for production
npm run build

# Start production server
npm run start
```

### Type Checking

```bash
# Run TypeScript type checking
npm run type-check

# Or with watch mode
npm run type-check:watch
```

## Application Testing

### Manual Testing Flow

#### 1. Sign Up Flow

1. Navigate to http://localhost:3000
2. Click "Sign Up" or navigate to http://localhost:3000/signup
3. Enter email and password (min 8 characters, must include uppercase, lowercase, and number)
4. Submit form
5. Verify redirect to task dashboard at http://localhost:3000/tasks
6. Verify session persists after page reload

#### 2. Sign In Flow

1. Navigate to http://localhost:3000/signin
2. Enter existing user credentials
3. Submit form
4. Verify redirect to task dashboard
5. Verify user menu shows email address

#### 3. Task Management Flow

**Create Task**:
1. Navigate to http://localhost:3000/tasks
2. Click "Create Task" button
3. Enter title (required, 1-500 characters)
4. Enter description (optional, max 2000 characters)
5. Submit form
6. Verify task appears in list immediately
7. Verify task persists after page reload

**View Task Details**:
1. Click on a task in the list
2. Verify full details displayed (title, description, timestamps)
3. Verify completion status shown correctly

**Edit Task**:
1. Click "Edit" on a task
2. Modify title or description
3. Submit form
4. Verify changes reflected in list
5. Verify updated_at timestamp changed

**Toggle Completion**:
1. Click checkbox on a task
2. Verify visual feedback (strikethrough, color change)
3. Verify backend state updated (check via API or page reload)

**Delete Task**:
1. Click "Delete" on a task
2. Confirm deletion in modal
3. Verify task removed from list
4. Verify task no longer exists (404 if accessed directly)

#### 4. Sign Out Flow

1. Click user menu in header
2. Click "Sign Out"
3. Verify redirect to signin page
4. Verify session cleared (cannot access /tasks without signin)

### Using Browser DevTools

**Check Network Requests**:
1. Open DevTools (F12)
2. Go to Network tab
3. Perform actions (create task, etc.)
4. Verify requests to http://localhost:8000/api/*
5. Verify Authorization header includes Bearer token
6. Verify response status codes (200, 201, 204, etc.)

**Check Console for Errors**:
1. Open DevTools Console tab
2. Verify no errors during normal operation
3. Check for validation errors when submitting invalid forms
4. Verify no JWT tokens logged (security check)

**Check Application State**:
1. Open React DevTools
2. Inspect component state
3. Verify session data in AuthProvider
4. Verify task list state in TaskList component

### Testing with Different Users

**User Isolation Test**:
1. Sign up as user1@example.com
2. Create tasks for user1
3. Sign out
4. Sign up as user2@example.com
5. Verify user2 sees empty task list (not user1's tasks)
6. Create tasks for user2
7. Sign out and sign in as user1
8. Verify user1 still sees only their own tasks

## Running Automated Tests

### Unit Tests

```bash
# Run all unit tests
npm run test

# Run with coverage
npm run test:coverage

# Run in watch mode
npm run test:watch

# Run specific test file
npm run test -- task-list.test.tsx
```

### Integration Tests

```bash
# Run integration tests (with MSW for API mocking)
npm run test:integration
```

### End-to-End Tests

```bash
# Install Playwright browsers (first time only)
npx playwright install

# Run E2E tests
npm run test:e2e

# Run E2E tests in UI mode
npm run test:e2e:ui

# Run specific E2E test
npx playwright test auth.spec.ts
```

**Sample E2E Test Scenarios**:
- Complete signup and signin flow
- Create, edit, and delete tasks
- Session persistence across page reloads
- Protected route redirection
- Error handling for network failures

## Verification Checklist

Use this checklist to verify the frontend is working correctly:

### Authentication
- [ ] **Sign Up**: New user can create account successfully
- [ ] **Sign In**: Existing user can authenticate successfully
- [ ] **Session Persistence**: Session survives page reload and browser restart
- [ ] **Protected Routes**: Unauthenticated users redirected to signin
- [ ] **Sign Out**: User can sign out and session is cleared
- [ ] **Auth Errors**: Invalid credentials show appropriate error messages

### Task Management
- [ ] **Create Task**: User can create task with title and description
- [ ] **List Tasks**: User sees all their tasks (and only their tasks)
- [ ] **View Task**: User can view full task details
- [ ] **Edit Task**: User can update task title and description
- [ ] **Toggle Completion**: User can mark tasks complete/incomplete
- [ ] **Delete Task**: User can delete tasks with confirmation
- [ ] **Empty State**: Empty task list shows helpful message

### UI/UX
- [ ] **Responsive Design**: Works on mobile (320px) and desktop (1920px)
- [ ] **Loading States**: Loading indicators shown during async operations
- [ ] **Error Messages**: Clear error messages for failed operations
- [ ] **Form Validation**: Client-side validation prevents invalid submissions
- [ ] **Visual Feedback**: Success/error states clearly communicated
- [ ] **Accessibility**: Keyboard navigation and screen reader support

### Integration
- [ ] **API Communication**: All requests include JWT token
- [ ] **CORS**: No CORS errors in browser console
- [ ] **Error Handling**: 401/403/404/422/500 errors handled gracefully
- [ ] **Network Errors**: Offline/timeout scenarios show user-friendly messages
- [ ] **Token Expiration**: Expired tokens trigger re-authentication

## Common Issues and Solutions

### Issue: Backend Connection Error

**Error**: `Network error` or `Failed to fetch`

**Solution**:
1. Verify backend is running: `curl http://localhost:8000/docs`
2. Check NEXT_PUBLIC_API_URL in .env.local
3. Verify CORS is configured on backend
4. Check browser console for CORS errors
5. Ensure backend allows origin http://localhost:3000

### Issue: Better Auth Database Error

**Error**: `relation "users" does not exist`

**Solution**:
1. Run Better Auth migrations: `npm run auth:migrate`
2. Verify DATABASE_URL is correct
3. Check database connection: `psql $DATABASE_URL`
4. Ensure PostgreSQL is running

### Issue: Session Not Persisting

**Error**: User signed out after page reload

**Solution**:
1. Check BETTER_AUTH_SECRET is set and matches backend
2. Verify cookies are enabled in browser
3. Check browser DevTools > Application > Cookies
4. Ensure httpOnly cookie is set
5. Verify session expiration time in Better Auth config

### Issue: Module Not Found Error

**Error**: `Cannot find module 'better-auth'`

**Solution**:
1. Delete node_modules: `rm -rf node_modules`
2. Delete package-lock.json: `rm package-lock.json`
3. Reinstall dependencies: `npm install`
4. Restart dev server: `npm run dev`

### Issue: TypeScript Errors

**Error**: Type errors in components

**Solution**:
1. Run type check: `npm run type-check`
2. Verify all types imported correctly
3. Check data-model.md for correct type definitions
4. Restart TypeScript server in IDE
5. Clear Next.js cache: `rm -rf .next`

### Issue: 401 Unauthorized on API Requests

**Error**: All API requests return 401

**Solution**:
1. Verify user is signed in (check session state)
2. Check Authorization header in Network tab
3. Verify JWT token is valid (not expired)
4. Check BETTER_AUTH_SECRET matches backend
5. Sign out and sign in again to get fresh token

### Issue: Tasks Not Loading

**Error**: Empty task list or loading forever

**Solution**:
1. Check browser console for errors
2. Verify backend API is accessible
3. Check Network tab for failed requests
4. Verify user_id is correctly extracted from JWT
5. Check backend logs for errors

## Development Workflow

### Making Changes

1. **Modify code** in `app/`, `components/`, or `lib/` directories
2. **Next.js auto-reloads** (Fast Refresh)
3. **Test changes** in browser
4. **Run type check** to catch type errors
5. **Run tests** to verify no regressions
6. **Commit changes** with descriptive message

### Adding New Components

1. Create component in `components/` directory
2. Define props interface with TypeScript
3. Add Zod validation if component has forms
4. Write unit tests in `__tests__/components/`
5. Update Storybook stories (if using Storybook)
6. Document component usage in comments

### Adding New Pages

1. Create page in `app/` directory (App Router structure)
2. Define page metadata (title, description)
3. Implement Server Component for data fetching
4. Add Client Components for interactivity
5. Protect route with middleware if needed
6. Write E2E tests for page flows

### Styling Guidelines

**Using Tailwind CSS**:
```tsx
// Good: Utility classes for common patterns
<button className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600">
  Click Me
</button>

// Good: Responsive design
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
  {/* Content */}
</div>

// Good: Dark mode support
<div className="bg-white dark:bg-gray-800 text-black dark:text-white">
  {/* Content */}
</div>
```

## Performance Optimization

### Monitoring Performance

```bash
# Build and analyze bundle size
npm run build
npm run analyze

# Run Lighthouse audit
npx lighthouse http://localhost:3000 --view
```

### Expected Performance Metrics

- **First Contentful Paint (FCP)**: <1.5s
- **Largest Contentful Paint (LCP)**: <2.5s
- **Time to Interactive (TTI)**: <3.5s
- **Cumulative Layout Shift (CLS)**: <0.1
- **First Input Delay (FID)**: <100ms

### Optimization Techniques

1. **Use Server Components**: Fetch data server-side when possible
2. **Code Splitting**: Dynamic imports for large components
3. **Image Optimization**: Use Next.js Image component
4. **Caching**: Leverage Next.js caching strategies
5. **Lazy Loading**: Load components on demand

## Debugging Tips

### Enable Debug Logging

```typescript
// lib/api-client.ts
const DEBUG = process.env.NODE_ENV === 'development';

if (DEBUG) {
  console.log('API Request:', { url, method, headers, body });
}
```

### React DevTools

1. Install React DevTools browser extension
2. Inspect component hierarchy
3. View component props and state
4. Profile component renders
5. Identify performance bottlenecks

### Network Debugging

1. Open DevTools Network tab
2. Filter by XHR/Fetch
3. Inspect request/response headers
4. Check request payload
5. Verify response status and body

## Next Steps

After verifying the frontend is working:

1. **Review Data Model**: Check `data-model.md` for type definitions
2. **Run Full Test Suite**: Ensure all tests pass
3. **Proceed to Tasks**: Run `/sp.tasks` to generate implementation task list
4. **Implement via Agent**: Use nextjs-ui-generator agent for implementation
5. **Integration Testing**: Test full stack (frontend + backend) together

## Additional Resources

- **Next.js Documentation**: https://nextjs.org/docs
- **Better Auth Documentation**: https://better-auth.com/docs
- **React Documentation**: https://react.dev
- **Tailwind CSS**: https://tailwindcss.com/docs
- **TypeScript Handbook**: https://www.typescriptlang.org/docs/handbook/
- **Data Model**: `data-model.md`
- **Research Notes**: `research.md`
- **Feature Spec**: `spec.md`

## Support

For issues or questions:
1. Check this quickstart guide
2. Review error messages in browser console
3. Consult research.md for implementation patterns
4. Check data-model.md for type definitions
5. Review Better Auth documentation for auth issues
6. Check backend logs for API errors
