// types/forms.ts - Form data types

export interface TaskCreateFormData {
  title: string;
  description: string;
}

export interface TaskUpdateFormData {
  title?: string;
  description?: string;
}

export interface SignUpFormData {
  email: string;
  password: string;
  confirmPassword: string;
}

export interface SignInFormData {
  email: string;
  password: string;
}
