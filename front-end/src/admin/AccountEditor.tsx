import { useState, type FormEvent } from 'react';

import { ApiError, apiFetch } from '../api/client';
import type { Me } from '../auth/types';

const control = 'rounded-lg border border-slate-300 px-3 py-2';

type Values = { mssv: string; isOrganizer: boolean; isAdmin: boolean; status: string };

function changesOf(account: Me, v: Values): Record<string, unknown> {
  const changes: Record<string, unknown> = {};
  const mssv = v.mssv.trim();
  if (mssv !== (account.mssv ?? '')) changes.mssv = mssv === '' ? null : mssv;
  if (v.isOrganizer !== account.canOrganize) changes.isOrganizer = v.isOrganizer;
  if (v.isAdmin !== account.canAdminister) changes.isAdmin = v.isAdmin;
  if (v.status !== account.status) changes.status = v.status;
  return changes;
}

function describe(changes: Record<string, unknown>): string[] {
  const lines: string[] = [];
  if ('mssv' in changes) {
    lines.push(changes.mssv === null ? 'Revoke MSSV' : 'Set MSSV to ' + String(changes.mssv));
  }
  if ('isOrganizer' in changes) {
    lines.push(changes.isOrganizer ? 'Grant Organizer' : 'Remove Organizer');
  }
  if ('isAdmin' in changes) lines.push(changes.isAdmin ? 'Grant Admin' : 'Remove Admin');
  if ('status' in changes) lines.push('Set status to ' + String(changes.status));
  return lines;
}

export function AccountEditor({
  account,
  onSaved,
  onCancel,
}: {
  account: Me;
  onSaved: (updated: Me) => void;
  onCancel: () => void;
}) {
  const [values, setValues] = useState<Values>({
    mssv: account.mssv ?? '',
    isOrganizer: account.canOrganize,
    isAdmin: account.canAdminister,
    status: account.status,
  });
  const [note, setNote] = useState('');
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const changes = changesOf(account, values);

  function review(e: FormEvent) {
    e.preventDefault();
    if (Object.keys(changes).length === 0) {
      setError('Change at least one field.');
    } else if (!note.trim()) {
      setError('Enter a note explaining the change.');
    } else {
      setError('');
      setConfirming(true);
    }
  }

  async function save() {
    setBusy(true);
    setError('');
    try {
      const updated = await apiFetch<Me>('/api/auth/accounts/' + account.id, {
        method: 'PATCH',
        json: { ...changes, note: note.trim() },
      });
      onSaved(updated);
    } catch (err) {
      setConfirming(false);
      setBusy(false);
      if (err instanceof ApiError && (err.status === 409 || err.status === 422)) {
        setError(err.message);
      } else if (err instanceof ApiError && err.status === 403) {
        setError('Only administrators can change accounts.');
      } else if (err instanceof ApiError && err.status === 404) {
        setError('This account no longer exists.');
      } else {
        setError('Could not save the changes. Check the account before trying again.');
      }
    }
  }

  return (
    <section aria-label={'Edit ' + account.fullName} className="space-y-3 rounded-lg border p-4">
      <h2 className="text-lg font-semibold">Edit {account.fullName}</h2>
      {confirming ? (
        <div className="space-y-3">
          <p>You are about to:</p>
          <ul className="list-disc pl-6">
            {describe(changes).map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
          <p className="text-sm">Note: {note.trim()}</p>
          <div className="flex gap-2">
            <button type="button" className={control} disabled={busy} onClick={() => void save()}>
              Confirm
            </button>
            <button
              type="button"
              className={control}
              disabled={busy}
              onClick={() => setConfirming(false)}
            >
              Back
            </button>
          </div>
        </div>
      ) : (
        <form onSubmit={review} className="space-y-3" noValidate>
          <div>
            <label htmlFor="edit-mssv" className="mb-1 block text-sm font-medium">
              MSSV (leave empty to revoke)
            </label>
            <input
              id="edit-mssv"
              value={values.mssv}
              onChange={(e) => setValues({ ...values, mssv: e.target.value })}
              className={control}
            />
          </div>
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={values.isOrganizer}
              onChange={(e) => setValues({ ...values, isOrganizer: e.target.checked })}
            />
            Organizer
          </label>
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={values.isAdmin}
              onChange={(e) => setValues({ ...values, isAdmin: e.target.checked })}
            />
            Admin
          </label>
          <div>
            <label htmlFor="edit-status" className="mb-1 block text-sm font-medium">
              Status
            </label>
            <select
              id="edit-status"
              value={values.status}
              onChange={(e) => setValues({ ...values, status: e.target.value })}
              className={control}
            >
              <option value="Active">Active</option>
              <option value="Disabled">Disabled</option>
            </select>
          </div>
          <div>
            <label htmlFor="edit-note" className="mb-1 block text-sm font-medium">
              Note (required)
            </label>
            <textarea
              id="edit-note"
              value={note}
              onChange={(e) => setNote(e.target.value)}
              className={control + ' w-full'}
            />
          </div>
          <div className="flex gap-2">
            <button type="submit" className={control}>
              Review changes
            </button>
            <button type="button" className={control} onClick={onCancel}>
              Cancel
            </button>
          </div>
        </form>
      )}
      {error && (
        <p role="alert" className="text-sm text-red-700">
          {error}
        </p>
      )}
    </section>
  );
}
