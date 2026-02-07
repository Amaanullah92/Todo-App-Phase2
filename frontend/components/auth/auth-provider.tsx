// components/auth/auth-provider.tsx - Auth context wrapper

"use client";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  // Better Auth handles session management via cookies
  // No additional provider needed for basic setup
  return <>{children}</>;
}
