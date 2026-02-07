// types/index.ts - Centralized type exports

// Core entities
export type { Task, TaskWithUIState } from './task';
export type { User, Session, AuthState } from './auth';

// Forms
export type {
  TaskCreateFormData,
  TaskUpdateFormData,
  SignUpFormData,
  SignInFormData,
} from './forms';

// API
export type {
  CreateTaskRequest,
  UpdateTaskRequest,
  TaskResponse,
  TaskListResponse,
  APIErrorResponse,
  APIErrorDetail,
  SignUpRequest,
  SignInRequest,
  AuthResponse,
} from './api';

// UI State
export type {
  TaskListState,
  TaskFormState,
  GlobalUIState,
  Notification,
  TaskFilter,
  TaskSortOption,
} from './ui-state';

// API Client
export type { APIClientConfig, APIResponse } from './api-client';
export { APIError } from './api-client';
