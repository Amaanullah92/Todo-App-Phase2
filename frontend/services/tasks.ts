// services/tasks.ts - Task API service with type-safe methods

import { api } from "@/lib/api-client";
import { Task } from "@/types/task";
import { CreateTaskRequest, UpdateTaskRequest } from "@/types/api";

export const taskService = {
  list: () => api.get<Task[]>("/api/tasks"),

  get: (id: number) => api.get<Task>(`/api/tasks/${id}`),

  create: (data: CreateTaskRequest) => api.post<Task>("/api/tasks", data),

  update: (id: number, data: UpdateTaskRequest) =>
    api.put<Task>(`/api/tasks/${id}`, data),

  toggleComplete: (id: number, completed: boolean) =>
    api.patch<Task>(`/api/tasks/${id}/complete`, { completed }),

  delete: (id: number) => api.delete(`/api/tasks/${id}`),
};
