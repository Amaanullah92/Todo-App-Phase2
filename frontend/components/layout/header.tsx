// components/layout/header.tsx - App header with navigation

import { UserMenu } from "@/components/auth/user-menu";

export function Header() {
  return (
    <header className="bg-white border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <div className="flex items-center">
            <a href="/" className="flex items-center">
              <h1 className="text-xl font-bold text-gray-900">TODO App</h1>
            </a>
          </div>
          <nav className="flex items-center gap-6">
            <UserMenu />
          </nav>
        </div>
      </div>
    </header>
  );
}
