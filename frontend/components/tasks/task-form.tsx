// components/tasks/task-form.tsx - Create/edit task form with validation

"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { taskCreateSchema, type TaskCreateInput } from "@/lib/validations/task";
import { taskService } from "@/services/tasks";
import { Task } from "@/types/task";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ErrorMessage } from "@/components/ui/error-message";

interface TaskFormProps {
  task?: Task;
  mode?: "create" | "edit";
}

export function TaskForm({ task, mode = "create" }: TaskFormProps) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<TaskCreateInput>({
    resolver: zodResolver(taskCreateSchema),
    defaultValues: {
      title: task?.title || "",
      description: task?.description || "",
    },
  });

  const onSubmit = async (data: TaskCreateInput) => {
    setIsLoading(true);
    setError(null);

    try {
      if (mode === "edit" && task) {
        await taskService.update(task.id, {
          title: data.title,
          description: data.description || undefined,
        });
      } else {
        await taskService.create({
          title: data.title,
          description: data.description || undefined,
        });
      }

      router.push("/tasks");
      router.refresh();
    } catch (err) {
      setError(`Failed to ${mode} task. Please try again.`);
      setIsLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
      {error && <ErrorMessage message={error} />}

      <Input
        {...register("title")}
        type="text"
        label="Title"
        placeholder="Enter task title"
        error={errors.title?.message}
        disabled={isLoading}
        autoFocus
      />

      <div>
        <label
          htmlFor="description"
          className="block text-sm font-medium text-gray-700 mb-1"
        >
          Description (optional)
        </label>
        <textarea
          {...register("description")}
          id="description"
          rows={4}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
          placeholder="Enter task description"
          disabled={isLoading}
        />
        {errors.description && (
          <p className="mt-1 text-sm text-red-600">{errors.description.message}</p>
        )}
      </div>

      <div className="flex gap-4">
        <Button
          type="submit"
          variant="primary"
          isLoading={isLoading}
          disabled={isLoading}
        >
          {mode === "edit" ? "Update Task" : "Create Task"}
        </Button>
        <Button
          type="button"
          variant="ghost"
          onClick={() => router.back()}
          disabled={isLoading}
        >
          Cancel
        </Button>
      </div>
    </form>
  );
}
