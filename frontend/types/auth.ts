// types/auth.ts - Authentication and session types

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
