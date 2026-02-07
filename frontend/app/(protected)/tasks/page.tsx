// app/(protected)/tasks/page.tsx - Task list page (Server Component)

import { auth } from "@/lib/auth";
import { headers } from "next/headers";
import { redirect } from "next/navigation";
import Link from "next/link";
import { TaskList } from "@/components/tasks/task-list";
import { Header } from "@/components/layout/header";
import { Footer } from "@/components/layout/footer";
import { Button } from "@/components/ui/button";

export const metadata = {
  title: "My Tasks - TODO App",
  description: "Manage your tasks",
};

export default async function TasksPage() {
  const session = await auth.api.getSession({
    headers: await headers(),
  });

  if (!session) {
    redirect("/signin");
  }

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 max-w-4xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">My Tasks</h1>
            <p className="mt-1 text-sm text-gray-600">
              Manage your personal task list
            </p>
          </div>
          <Link href="/tasks/new">
            <Button variant="primary">Create Task</Button>
          </Link>
        </div>

        <TaskList />
      </main>

      <Footer />
    </div>
  );
}
