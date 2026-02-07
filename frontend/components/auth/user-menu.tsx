// components/auth/user-menu.tsx - User menu with sign out

"use client";

import { useSession, signOut } from "@/lib/auth-client";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { LoadingSpinner } from "@/components/ui/loading-spinner";

export function UserMenu() {
  const { data: session, isPending } = useSession();
  const router = useRouter();

  const handleSignOut = async () => {
    await signOut();
    router.push("/signin");
  };

  if (isPending) {
    return <LoadingSpinner size="sm" />;
  }

  if (!session) {
    return (
      <div className="flex items-center gap-4">
        <a
          href="/signin"
          className="text-sm font-medium text-gray-700 hover:text-gray-900"
        >
          Sign In
        </a>
        <Button variant="primary" size="sm" onClick={() => router.push("/signup")}>
          Sign Up
        </Button>
      </div>
    );
  }

  return (
    <div className="flex items-center gap-4">
      <span className="text-sm text-gray-700">{session.user.email}</span>
      <Button variant="ghost" size="sm" onClick={handleSignOut}>
        Sign Out
      </Button>
    </div>
  );
}
