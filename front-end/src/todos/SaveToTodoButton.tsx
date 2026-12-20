import { useState } from 'react';

import { createTodo, currentAcademicYear, SEMESTERS, todoErrorMessage } from './api';

const field = 'rounded-lg border border-slate-300 px-2 py-1';

/** "Save to To-Do" for the event detail screen (SCR-04): links the item to a Published event. */
export function SaveToTodoButton({ eventId, eventTitle }: { eventId: number; eventTitle: string }) {
  const [open, setOpen] = useState(false);
  const [year, setYear] = useState(currentAcademicYear());
  const [semester, setSemester] = useState('1');
  const [state, setState] = useState<'idle' | 'saving' | 'saved'>('idle');
  const [error, setError] = useState('');

  async function save() {
    setState('saving');
    setError('');
    try {
      await createTodo({
        academicYear: year,
        semester,
        title: eventTitle.trim().slice(0, 200),
        relatedEventId: eventId,
      });
      setState('saved');
    } catch (failure) {
      setError(todoErrorMessage(failure));
      setState('idle');
    }
  }

  if (state === 'saved') return <p role="status">Saved to your To-Do list.</p>;
  if (!open) {
    return (
      <button type="button" className={field} onClick={() => setOpen(true)}>
        Save to To-Do
      </button>
    );
  }
  return (
    <div className="flex flex-wrap items-end gap-2">
      <label className="text-sm">
        Academic year
        <input
          className={field + ' ml-2 w-28'}
          value={year}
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
          {Object.entries(SEMESTERS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </select>
      </label>
      <button type="button" className={field} disabled={state === 'saving'} onClick={save}>
        {state === 'saving' ? 'Saving…' : 'Add to list'}
      </button>
      {error && (
        <p role="alert" className="w-full text-sm text-rose-700">
          {error}
        </p>
      )}
    </div>
  );
}
