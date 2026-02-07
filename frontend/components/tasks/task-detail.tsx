// components/tasks/task-detail.tsx - Task detail view component

"use client";

import { Task } from "@/types/task";
import { formatFullDate } from "@/lib/date-utils";

interface TaskDetailProps {
  task: Task;
}

export function TaskDetail({ task }: TaskDetailProps) {
  return (
    <div className="space-y-6">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Title
        </label>
        <p className="text-lg font-medium text-gray-900">{task.title}</p>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Description
        </label>
        <p className="text-gray-700 whitespace-pre-wrap">
          {task.description || "No description provided"}
        </p>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Status
        </label>
        <span
          className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
            task.completed
              ? "bg-green-100 text-green-800"
              : "bg-yellow-100 text-yellow-800"
          }`}
        >
          {task.completed ? "Completed" : "Active"}
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Created
          </label>
          <p className="text-gray-700">{formatFullDate(task.created_at)}</p>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Last Updated
          </label>
          <p className="text-gray-700">{formatFullDate(task.updated_at)}</p>
        </div>
      </div>
    </div>
  );
}
