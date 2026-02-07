# TODO App - Frontend

A modern, multi-user task management application built with Next.js 16+ App Router, Better Auth, and TypeScript.

## Features

- **User Authentication**: Secure signup/signin with Better Auth and JWT tokens
- **Task Management**: Full CRUD operations for tasks
- **Multi-User Support**: Each user sees only their own tasks
- **Responsive Design**: Works on mobile (320px) to desktop (1920px)
- **Type-Safe**: Built with TypeScript for reliability
- **Modern UI**: Clean, accessible interface with Tailwind CSS

## Tech Stack

- **Framework**: Next.js 16+ with App Router
- **Authentication**: Better Auth 1.0+ with httpOnly cookies
- **Validation**: Zod 3.22+ with React Hook Form 7.49+
- **Styling**: Tailwind CSS 3.4+
- **Backend API**: FastAPI (must be running on http://localhost:8000)
- **Database**: Neon Serverless PostgreSQL (shared with backend)

## Prerequisites

- Node.js 20.x or higher
- npm or yarn package manager
- PostgreSQL database (for Better Auth user storage)
- Backend API running on http://localhost:8000

## Setup Instructions

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env.local` and update the values:

```bash
cp .env.example .env.local
```

Edit `.env.local`:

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

**Important**:
- `BETTER_AUTH_SECRET` must be at least 32 characters
- `DATABASE_URL` should point to the same PostgreSQL database used by the backend
- Never commit `.env.local` to version control

### 3. Initialize Better Auth Database

Better Auth needs to create its own tables for user management:

```bash
npx better-auth migrate
```

This creates:
- `users` table - User accounts
- `sessions` table - Active user sessions
- `verification_tokens` table - Email verification (if enabled)

### 4. Verify Backend is Running

Before starting the frontend, ensure the backend API is accessible:

```bash
curl http://localhost:8000/docs
```

If the backend is not running, start it first:

```bash
cd ../backend
uvicorn src.api.main:app --reload --port 8000
```

## Running the Application

### Development Server

```bash
npm run dev
```

The application will be available at:
- **Frontend**: http://localhost:3000
- **API Routes**: http://localhost:3000/api/*
- **Better Auth**: http://localhost:3000/api/auth/*

### Production Build

```bash
npm run build
npm run start
```

### Type Checking

```bash
npm run type-check
```

## Project Structure

```
frontend/
├── app/
│   ├── (auth)/              # Unauthenticated routes
│   │   ├── signin/
│   │   └── signup/
│   ├── (protected)/         # Protected routes (require auth)
│   │   └── tasks/
│   ├── api/auth/[...all]/   # Better Auth API routes
│   ├── layout.tsx           # Root layout with AuthProvider
│   ├── page.tsx             # Landing page
│   └── globals.css          # Global styles
├── components/
│   ├── auth/                # Authentication components
│   ├── tasks/               # Task management components
│   ├── ui/                  # Reusable UI components
│   └── layout/              # Layout components
├── lib/
│   ├── auth.ts              # Better Auth server config
│   ├── auth-client.ts       # Better Auth client hooks
│   ├── api-client.ts        # Centralized API client
│   ├── validations/         # Zod validation schemas
│   └── [utilities]          # Helper functions
├── types/                   # TypeScript type definitions
├── services/                # API service layer
├── middleware.ts            # Route protection middleware
└── [config files]           # Next.js, TypeScript, Tailwind configs
```

## Usage

### Sign Up

1. Navigate to http://localhost:3000
2. Click "Sign Up" or go to http://localhost:3000/signup
3. Enter email and password (min 8 characters, must include uppercase, lowercase, and number)
4. Submit form - you'll be automatically signed in and redirected to tasks

### Sign In

1. Navigate to http://localhost:3000/signin
2. Enter existing credentials
3. Submit form - redirected to task dashboard

### Task Management

**Create Task**:
1. Click "Create Task" button
2. Enter title (required, 1-500 characters)
3. Enter description (optional, max 2000 characters)
4. Submit - task appears in list immediately

**View Task**:
- Click on any task in the list to view full details

**Edit Task**:
1. Click "Edit" on a task or view task details and click "Edit Task"
2. Modify title or description
3. Submit - changes reflected immediately

**Toggle Completion**:
- Click checkbox on any task to mark complete/incomplete

**Delete Task**:
1. Click "Delete" on a task
2. Confirm deletion in modal
3. Task removed from list

### Sign Out

1. Click user menu in header (shows your email)
2. Click "Sign Out"
3. Session cleared, redirected to signin

## Security Features

- **httpOnly Cookies**: JWT tokens stored securely, not accessible via JavaScript
- **CSRF Protection**: SameSite cookie attributes prevent cross-site attacks
- **Route Protection**: Middleware enforces authentication at edge
- **User Isolation**: Backend validates all requests, users see only their own data
- **Input Validation**: Client-side validation with Zod, server-side validation on backend

## Troubleshooting

### Backend Connection Error

**Error**: `Network error` or `Failed to fetch`

**Solution**:
1. Verify backend is running: `curl http://localhost:8000/docs`
2. Check `NEXT_PUBLIC_API_URL` in `.env.local`
3. Verify CORS is configured on backend to allow `http://localhost:3000`

### Better Auth Database Error

**Error**: `relation "users" does not exist`

**Solution**:
1. Run Better Auth migrations: `npx better-auth migrate`
2. Verify `DATABASE_URL` is correct
3. Ensure PostgreSQL is running

### Session Not Persisting

**Error**: User signed out after page reload

**Solution**:
1. Check `BETTER_AUTH_SECRET` is set and matches backend
2. Verify cookies are enabled in browser
3. Check browser DevTools > Application > Cookies for httpOnly cookie

### TypeScript Errors

**Solution**:
1. Run type check: `npm run type-check`
2. Restart TypeScript server in IDE
3. Clear Next.js cache: `rm -rf .next`

## Development Workflow

### Making Changes

1. Modify code in `app/`, `components/`, or `lib/`
2. Next.js auto-reloads (Fast Refresh)
3. Test changes in browser
4. Run type check: `npm run type-check`

### Adding Components

1. Create component in appropriate directory
2. Define props interface with TypeScript
3. Add Zod validation if component has forms
4. Export from component file

## Performance

- **First Contentful Paint (FCP)**: < 1.5s
- **Task Operations**: Complete within 2 seconds
- **Loading States**: Displayed for operations > 500ms
- **Responsive**: 320px (mobile) to 1920px (desktop)

## License

MIT

## Support

For issues or questions, refer to:
- Feature specification: `../specs/003-frontend-app/spec.md`
- Implementation plan: `../specs/003-frontend-app/plan.md`
- Quickstart guide: `../specs/003-frontend-app/quickstart.md`
