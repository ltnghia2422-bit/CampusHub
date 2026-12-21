import { FormEvent, useCallback, useEffect, useState } from 'react';

import {
  createTodo,
  currentAcademicYear,
  deleteTodo,
  listTodos,
  SEMESTERS,
  todoErrorMessage,
  updateTodo,
  type NewTodo,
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

/** `datetime-local` has no zone; the app shows Vietnam time (Asia/Ho_Chi_Minh, UTC+7). */
function toIso(local: string): string | null {
  return local ? `${local}:00+07:00` : null;
}

function toLocalInput(value: string | null): string {
  if (!value) return '';
  const shifted = new Date(new Date(value).getTime() + 7 * 3600_000);
  return shifted.toISOString().slice(0, 16);
}

function EditForm({
  todo,
  busy,
  onSave,
  onCancel,
}: {
  todo: Todo;
  busy: boolean;
  onSave: (changes: Partial<NewTodo>) => void;
  onCancel: () => void;
}) {
  const [title, setTitle] = useState(todo.title);
  const [description, setDescription] = useState(todo.description ?? '');
  const [due, setDue] = useState(toLocalInput(todo.dueDate));
  const [year, setYear] = useState(todo.academicYear);
  const [term, setTerm] = useState(todo.semester);
  function submit(event: FormEvent) {
    event.preventDefault();
    onSave({
      title,
      description: description.trim() ? description : null,
      dueDate: toIso(due),
      academicYear: year.trim(),
      semester: term,
    });
  }
  return (
    <form
      className="flex flex-1 flex-wrap gap-2"
      onSubmit={submit}
      aria-label={`Edit: ${todo.title}`}
    >
      <input
        className={field + ' min-w-48 flex-1'}
        aria-label="Item title"
        value={title}
        maxLength={200}
        onChange={(e) => setTitle(e.target.value)}
      />
      <input
        className={field + ' w-32'}
        aria-label="Item academic year"
        value={year}
        onChange={(e) => setYear(e.target.value)}
      />
      <select
        className={field}
        aria-label="Item term"
        value={term}
        onChange={(e) => setTerm(e.target.value)}
      >
        {Object.entries(SEMESTERS).map(([value, label]) => (
          <option key={value} value={value}>
            {label}
          </option>
        ))}
      </select>
      <input
        className={field}
        type="datetime-local"
        aria-label="Item due date"
        value={due}
        onChange={(e) => setDue(e.target.value)}
      />
      <textarea
        className={field + ' w-full'}
        aria-label="Item description"
        value={description}
        maxLength={2000}
        onChange={(e) => setDescription(e.target.value)}
      />
      <button className={field} disabled={busy || !title.trim()}>
        Save
      </button>
      <button type="button" className={field} onClick={onCancel}>
        Cancel
      </button>
    </form>
  );
}

/** Study Corner (F09-A, FR-57): personal to-do items grouped by academic year and semester. */
export function TodoPage() {
  const [year, setYear] = useState(currentAcademicYear());
  const [semester, setSemester] = useState('');
  const [items, setItems] = useState<Todo[] | null>(null);
  const [error, setError] = useState('');
  const [title, setTitle] = useState('');
  const [formSemester, setFormSemester] = useState('1');
  const [description, setDescription] = useState('');
  const [due, setDue] = useState('');
  const [editing, setEditing] = useState<number | null>(null);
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
      await createTodo({
        academicYear: year.trim(),
        semester: formSemester,
        title,
        description: description.trim() ? description : null,
        dueDate: toIso(due),
      });
      setTitle('');
      setDescription('');
      setDue('');
    });
  }

  return (
    <main className="planner">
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

      <div className="planner-body">
        <form className="task-form" onSubmit={add}>
          <h2>New task</h2>
          <label>
            Task title
            <input
              className={field}
              aria-label="New to-do title"
              placeholder="What do you need to do?"
              value={title}
              maxLength={200}
              onChange={(e) => setTitle(e.target.value)}
            />
          </label>
          <label>
            Semester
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
          </label>
          <label>
            Due date (UTC+7)
            <input
              className={field}
              type="datetime-local"
              aria-label="New item due date"
              value={due}
              onChange={(e) => setDue(e.target.value)}
            />
          </label>
          <label>
            Details
            <textarea
              className={field + ' w-full'}
              aria-label="New item description"
              placeholder="Details (optional)"
              value={description}
              maxLength={2000}
              onChange={(e) => setDescription(e.target.value)}
            />
          </label>
          <button className="primary" disabled={busy || !title.trim()}>
            Add
          </button>
        </form>
        <section>
          <h2>My tasks</h2>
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
                {editing === todo.id ? (
                  <EditForm
                    todo={todo}
                    busy={busy}
                    onCancel={() => setEditing(null)}
                    onSave={(changes) =>
                      void run(async () => {
                        await updateTodo(todo.id, changes);
                        setEditing(null);
                      })
                    }
                  />
                ) : (
                  <div className="flex-1">
                    <p className={todo.isCompleted ? 'line-through text-slate-500' : 'font-medium'}>
                      {todo.title}
                    </p>
                    <p className="text-sm text-slate-600">
                      {todo.academicYear} · {SEMESTERS[todo.semester] ?? todo.semester}
                      {todo.dueDate && ` · due ${dueLabel(todo.dueDate)}`}
                      {todo.relatedEventId !== null && ` · event #${todo.relatedEventId}`}
                    </p>
                    {todo.description && (
                      <p className="mt-1 whitespace-pre-line text-sm">{todo.description}</p>
                    )}
                  </div>
                )}
                {editing !== todo.id && (
                  <button
                    type="button"
                    className={field}
                    aria-label={`Edit: ${todo.title}`}
                    disabled={busy}
                    onClick={() => setEditing(todo.id)}
                  >
                    Edit
                  </button>
                )}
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
        </section>
      </div>
    </main>
  );
}
