import { apiFetch, ApiError } from '../api/client';

export type Todo = {
  id: number;
  academicYear: string;
  semester: string;
  title: string;
  description: string | null;
  dueDate: string | null;
  isCompleted: boolean;
  relatedEventId: number | null;
  createdAt: string;
  updatedAt: string;
};

export type NewTodo = {
  academicYear: string;
  semester: string;
  title: string;
  description?: string | null;
  dueDate?: string | null;
  relatedEventId?: number | null;
};

export const SEMESTERS: Record<string, string> = {
  '1': 'Semester 1',
  '2': 'Semester 2',
  '3': 'Summer',
};

const ROOT = '/api/students/me/todos';

/** Academic years start in August: September 2026 belongs to 2026-2027, March 2027 as well. */
export function currentAcademicYear(now: Date = new Date()): string {
  const start = now.getMonth() >= 7 ? now.getFullYear() : now.getFullYear() - 1;
  return `${start}-${start + 1}`;
}

export function todoErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 403) return 'Only students with an assigned MSSV can use the To-Do list.';
    if (error.status === 404) return 'This item no longer exists.';
    if (error.status === 422) {
      // The API sends `fields` as a list of {field, message}; the client types it as a record.
      const first: unknown = error.fields ? Object.values(error.fields)[0] : undefined;
      if (typeof first === 'string') return first;
      const message = (first as { message?: unknown } | undefined)?.message;
      return typeof message === 'string' ? message : error.message;
    }
    if (error.status === 0) return error.message;
  }
  return 'Something went wrong. Try again.';
}

export async function listTodos(academicYear?: string, semester?: string): Promise<Todo[]> {
  const query = new URLSearchParams();
  if (academicYear) query.set('academicYear', academicYear);
  if (semester) query.set('semester', semester);
  const suffix = query.size ? `?${query}` : '';
  return (await apiFetch<{ items: Todo[] }>(ROOT + suffix)).items;
}

export function createTodo(todo: NewTodo): Promise<Todo> {
  return apiFetch<Todo>(ROOT, { method: 'POST', json: todo });
}

export function updateTodo(id: number, changes: Partial<NewTodo> & { isCompleted?: boolean }) {
  return apiFetch<Todo>(`${ROOT}/${id}`, { method: 'PATCH', json: changes });
}

export function deleteTodo(id: number): Promise<void> {
  return apiFetch<void>(`${ROOT}/${id}`, { method: 'DELETE' });
}
