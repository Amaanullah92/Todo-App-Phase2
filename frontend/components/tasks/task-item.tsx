// components/tasks/task-item.tsx - Individual task item display

"use client";

import { useState } from "react";
import Link from "next/link";
import { Task } from "@/types/task";
import { taskService } from "@/services/tasks";
import { formatTaskDate } from "@/lib/date-utils";
import { Button } from "@/components/ui/button";
import { Modal } from "@/components/ui/modal";
import { ErrorMessage } from "@/components/ui/error-message";

interface TaskItemProps {
  task: Task;
  onUpdate: () => void;
}

export function TaskItem({ task, onUpdate }: TaskItemProps) {
  const [isDeleting, setIsDeleting] = useState(false);
  const [isToggling, setIsToggling] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleToggleComplete = async () => {
    setIsToggling(true);
    setError(null);

    try {
      await taskService.toggleComplete(task.id, !task.completed);
      onUpdate();
    } catch (err) {
      setError("Failed to update task");
    } finally {
      setIsToggling(false);
    }
  };

  const handleDelete = async () => {
    setIsDeleting(true);
    setError(null);

    try {
      await taskService.delete(task.id);
      setShowDeleteModal(false);
      onUpdate();
    } catch (err) {
      setError("Failed to delete task");
      setIsDeleting(false);
    }
  };

  return (
    <>
      <div className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
        {error && <ErrorMessage message={error} className="mb-4" />}

        <div className="flex items-start gap-4">
          <input
            type="checkbox"
            checked={task.completed}
            onChange={handleToggleComplete}
            disabled={isToggling}
            className="mt-1 h-5 w-5 rounded border-gray-300 text-primary-600 focus:ring-primary-500 disabled:opacity-50"
            aria-label={`Mark "${task.title}" as ${task.completed ? 'incomplete' : 'complete'}`}
          />

          <div className="flex-1 min-w-0">
            <Link href={`/tasks/${task.id}`}>
              <h3
                className={`text-lg font-medium hover:text-primary-600 transition-colors ${
                  task.completed ? "line-through text-gray-500" : "text-gray-900"
                }`}
              >
                {task.title}
              </h3>
            </Link>

            {task.description && (
              <p className="mt-1 text-sm text-gray-600 line-clamp-2">
                {task.description}
              </p>
            )}

            <div className="mt-2 flex items-center gap-4 text-xs text-gray-500">
              <span>Created {formatTaskDate(task.created_at)}</span>
              {task.updated_at !== task.created_at && (
                <span>Updated {formatTaskDate(task.updated_at)}</span>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2">
            <Link href={`/tasks/${task.id}`}>
              <Button variant="ghost" size="sm">
                Edit
              </Button>
            </Link>
            <Button
              variant="danger"
              size="sm"
              onClick={() => setShowDeleteModal(true)}
              disabled={isDeleting}
            >
              Delete
            </Button>
          </div>
        </div>
      </div>

      <Modal
        isOpen={showDeleteModal}
        onClose={() => setShowDeleteModal(false)}
        onConfirm={handleDelete}
        title="Delete Task"
        message={`Are you sure you want to delete "${task.title}"? This action cannot be undone.`}
        confirmText="Delete"
        cancelText="Cancel"
        variant="danger"
        isLoading={isDeleting}
      />
    </>
  );
}
