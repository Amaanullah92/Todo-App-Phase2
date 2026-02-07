// types/task.ts - Task entity types

export interface Task {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  owner_id: string;
  created_at: string; // ISO 8601 datetime string
  updated_at: string; // ISO 8601 datetime string
}

export interface TaskWithUIState extends Task {
  // UI-only properties (not persisted to backend)
  isLoading?: boolean;      // True when operation in progress
  isOptimistic?: boolean;   // True for optimistic UI updates
  error?: string;           // Error message if operation failed
}
