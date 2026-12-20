import { FormEvent, useCallback, useEffect, useState } from 'react';

import {
  createTodo,
  currentAcademicYear,
  deleteTodo,
  listTodos,
  SEMESTERS,
  todoErrorMessage,
  updateTodo,
  type Todo,
} from './api';

const field = 'rounded-lg border border-slate-300 px-3 py-2 disabled:opacity-50';

function dueLabel(value: string | null): string {
  if (!value) return '';
  return new Date(value).toLocaleString('en-GB', {
    timeZone: 'Asia/Ho_Chi_Minh',
    dateStyle: 'medium',
    timeStyle: 'short',
  });
}

/** Study Corner (F09-A, FR-57): personal to-do items grouped by academic year and semester. */
export function TodoPage() {
  const [year, setYear] = useState(currentAcademicYear());
  const [semester, setSemester] = useState('');
  const [items, setItems] = useState<Todo[] | null>(null);
  const [error, setError] = useState('');
  const [title, setTitle] = useState('');
  const [formSemester, setFormSemester] = useState('1');
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    setError('');
    try {
      setItems(await listTodos(year.trim() || undefined, semester || undefined));
    } catch (failure) {
      setItems([]);
      setError(todoErrorMessage(failure));
    }
  }, [year, semester]);

  useEffect(() => {
    void load();
  }, [load]);

  async function run(action: () => Promise<unknown>) {
    setBusy(true);
    setError('');
    try {
      await action();
      await load();
    } catch (failure) {
      setError(todoErrorMessage(failure));
    } finally {
      setBusy(false);
    }
  }

  function add(event: FormEvent) {
    event.preventDefault();
    void run(async () => {
      await createTodo({ academicYear: year.trim(), semester: formSemester, title });
      setTitle('');
    });
  }

  return (
    <main className="mx-auto max-w-3xl p-6 text-slate-900">
      <p className="mb-2 text-sm font-semibold text-teal-800">CampusHub / Student</p>
      <h1 className="text-3xl font-bold">Study Corner (To-Do)</h1>

      <div className="my-5 flex flex-wrap items-end gap-3">
        <label className="text-sm">
          Academic year
          <input
            className={field + ' ml-2 w-32'}
            value={year}
            placeholder="2026-2027"
            onChange={(e) => setYear(e.target.value)}
          />
        </label>
        <label className="text-sm">
          Term
          <select
            className={field + ' ml-2'}
            value={semester}
            onChange={(e) => setSemester(e.target.value)}
          >
            <option value="">All terms</option>
            {Object.entries(SEMESTERS).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
      </div>

      <form className="mb-6 flex flex-wrap gap-2" onSubmit={add}>
        <input
          className={field + ' min-w-64 flex-1'}
          aria-label="New to-do title"
          placeholder="What do you need to do?"
          value={title}
          maxLength={200}
          onChange={(e) => setTitle(e.target.value)}
        />
        <select
          className={field}
          aria-label="Term of the new item"
          value={formSemester}
          onChange={(e) => setFormSemester(e.target.value)}
        >
          {Object.entries(SEMESTERS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
        <button className={field} disabled={busy || !title.trim()}>
          Add
        </button>
      </form>

      {error && (
        <p role="alert" className="mb-4 rounded-lg bg-rose-50 p-3 text-rose-800">
          {error}
        </p>
      )}
      {items === null && <p>Loading…</p>}
      {items?.length === 0 && !error && <p>No to-do items for this selection yet.</p>}
      <ul className="space-y-2">
        {items?.map((todo) => (
          <li
            key={todo.id}
            className="flex items-center gap-3 rounded-xl border border-slate-200 p-3"
          >
            <input
              type="checkbox"
              aria-label={`Done: ${todo.title}`}
              checked={todo.isCompleted}
              disabled={busy}
              onChange={(e) =>
                void run(() => updateTodo(todo.id, { isCompleted: e.target.checked }))
              }
            />
            <div className="flex-1">
              <p className={todo.isCompleted ? 'line-through text-slate-500' : 'font-medium'}>
                {todo.title}
              </p>
              <p className="text-sm text-slate-600">
                {todo.academicYear} · {SEMESTERS[todo.semester] ?? todo.semester}
                {todo.dueDate && ` · due ${dueLabel(todo.dueDate)}`}
                {todo.relatedEventId !== null && ` · event #${todo.relatedEventId}`}
              </p>
            </div>
            <button
              type="button"
              className={field}
              aria-label={`Delete: ${todo.title}`}
              disabled={busy}
              onClick={() => void run(() => deleteTodo(todo.id))}
            >
              Delete
            </button>
          </li>
        ))}
      </ul>
    </main>
  );
}
