// types/ui-state.ts - UI state management types

import { Task } from './task';

export interface TaskListState {
  tasks: Task[];
  isLoading: boolean;
  error: string | null;
  filter: TaskFilter;
  sortBy: TaskSortOption;
}

export type TaskFilter = "all" | "active" | "completed";

export type TaskSortOption = "created_asc" | "created_desc" | "title_asc" | "title_desc";

export interface TaskFormState {
  mode: "create" | "edit";
  isSubmitting: boolean;
  error: string | null;
  validationErrors: Record<string, string>;
}

export interface GlobalUIState {
  isSidebarOpen: boolean;
  theme: "light" | "dark" | "system";
  notifications: Notification[];
}

export interface Notification {
  id: string;
  type: "success" | "error" | "info" | "warning";
  message: string;
  duration?: number; // Auto-dismiss after N milliseconds
}
