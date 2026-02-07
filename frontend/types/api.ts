// types/api.ts - API request/response types

// Task API types
export interface CreateTaskRequest {
  title: string;
  description?: string;
}

export interface UpdateTaskRequest {
  title?: string;
  description?: string;
}

export interface TaskResponse {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  owner_id: string;
  created_at: string;
  updated_at: string;
}

export type TaskListResponse = TaskResponse[];

// Error response from backend
export interface APIErrorDetail {
  loc: string[];
  msg: string;
  type: string;
}

export interface APIErrorResponse {
  detail: string | APIErrorDetail[];
}

// Authentication API types
export interface SignUpRequest {
  email: string;
  password: string;
}

export interface SignInRequest {
  email: string;
  password: string;
}

export interface AuthResponse {
  user: {
    id: string;
    email: string;
    name?: string;
  };
  session: {
    token: string;
    expiresAt: string;
  };
}
