// app/(protected)/tasks/[id]/page.tsx - Task detail/edit page

import { auth } from "@/lib/auth";
import { headers } from "next/headers";
import { redirect, notFound } from "next/navigation";
import { serverApi } from "@/lib/api-server";
import { Task } from "@/types/task";
import { TaskDetail } from "@/components/tasks/task-detail";
import { TaskForm } from "@/components/tasks/task-form";
import { Header } from "@/components/layout/header";
import { Footer } from "@/components/layout/footer";
import { Button } from "@/components/ui/button";
import Link from "next/link";

interface TaskPageProps {
  params: Promise<{
    id: string;
  }>;
  searchParams: Promise<{
    edit?: string;
  }>;
}

export async function generateMetadata({ params }: TaskPageProps) {
  const { id } = await params;
  return {
    title: `Task #${id} - TODO App`,
    description: "View and edit task details",
  };
}

export default async function TaskPage({ params, searchParams }: TaskPageProps) {
  const session = await auth.api.getSession({
    headers: await headers(),
  });

  if (!session) {
    redirect("/signin");
  }

  const { id } = await params;
  const taskId = parseInt(id, 10);

  if (isNaN(taskId)) {
    notFound();
  }

  let task: Task;
  try {
    task = await serverApi.get<Task>(`/api/tasks/${taskId}`);
  } catch (error) {
    notFound();
  }

  const { edit } = await searchParams;
  const isEditMode = edit === "true";

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 max-w-2xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-8 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">
              {isEditMode ? "Edit Task" : "Task Details"}
            </h1>
            <p className="mt-1 text-sm text-gray-600">
              {isEditMode ? "Update task information" : "View task information"}
            </p>
          </div>
          <Link href="/tasks">
            <Button variant="ghost">Back to Tasks</Button>
          </Link>
        </div>

        <div className="bg-white shadow sm:rounded-lg p-6">
          {isEditMode ? (
            <TaskForm task={task} mode="edit" />
          ) : (
            <>
              <TaskDetail task={task} />
              <div className="mt-8 flex gap-4">
                <Link href={`/tasks/${task.id}?edit=true`}>
                  <Button variant="primary">Edit Task</Button>
                </Link>
                <Link href="/tasks">
                  <Button variant="ghost">Back to List</Button>
                </Link>
              </div>
            </>
          )}
        </div>
      </main>

      <Footer />
    </div>
  );
}
