// app/(protected)/tasks/new/page.tsx - Create task page

import { auth } from "@/lib/auth";
import { headers } from "next/headers";
import { redirect } from "next/navigation";
import { TaskForm } from "@/components/tasks/task-form";
import { Header } from "@/components/layout/header";
import { Footer } from "@/components/layout/footer";

export const metadata = {
  title: "Create Task - TODO App",
  description: "Create a new task",
};

export default async function NewTaskPage() {
  const session = await auth.api.getSession({
    headers: await headers(),
  });

  if (!session) {
    redirect("/signin");
  }

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 max-w-2xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Create Task</h1>
          <p className="mt-1 text-sm text-gray-600">
            Add a new task to your list
          </p>
        </div>

        <div className="bg-white shadow sm:rounded-lg p-6">
          <TaskForm mode="create" />
        </div>
      </main>

      <Footer />
    </div>
  );
}
