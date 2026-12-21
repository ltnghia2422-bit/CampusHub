import { useState, type FormEvent } from 'react';
import { Link, Navigate } from 'react-router-dom';

import { ApiError, apiFetch } from '../api/client';
import { useAuth } from './useAuth';

type OrganizerRequest = {
  id: number;
  status: string;
  note: string | null;
  submittedAt: string;
  decisionNote: string | null;
  decidedAt: string | null;
};

export function OrganizerRequestPage() {
  const { user, loading: restoringSession } = useAuth();
  const [note, setNote] = useState('');
  const [request, setRequest] = useState<OrganizerRequest | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  if (restoringSession) return <p className="p-6">Loading…</p>;
  if (!user) return <Navigate to="/login" replace />;
  if (user.canOrganize || user.canAdminister) return <Navigate to="/" replace />;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError('');
    setLoading(true);

    try {
      const result = await apiFetch<OrganizerRequest>('/api/auth/organizer-requests', {
        method: 'POST',
        json: { note: note.trim() || null },
      });
      setRequest(result);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to submit your request.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto max-w-2xl space-y-6 p-6">
      <div>
        <Link to="/" className="text-sm text-blue-700 underline">
          Back to home
        </Link>
        <h1 className="mt-3 text-2xl font-semibold">Request Organizer access</h1>
        <p className="mt-2 text-sm text-slate-600">
          Tell the administrators why you would like to become an Organizer.
        </p>
      </div>

      {request ? (
        <section className="rounded-xl border border-slate-200 p-5" aria-live="polite">
          <h2 className="font-semibold">Request submitted</h2>
          <p className="mt-2">
            Current status: <strong>{request.status}</strong>
          </p>
          <p className="mt-2 text-sm text-slate-600">
            Submitted at: {new Date(request.submittedAt).toLocaleString()}
          </p>
          {request.note && <p className="mt-3 text-sm">Your note: {request.note}</p>}
        </section>
      ) : (
        <form onSubmit={submit} className="space-y-4">
          <label className="block space-y-2">
            <span className="font-medium">Why do you want to become an Organizer?</span>
            <textarea
              value={note}
              onChange={(event) => setNote(event.target.value)}
              rows={5}
              className="w-full rounded-lg border border-slate-300 p-3"
              placeholder="Describe your experience or the activities you plan to organize (optional)."
            />
          </label>

          {error && (
            <p role="alert" className="text-sm text-red-700">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="rounded-lg bg-blue-700 px-4 py-2 text-white disabled:opacity-50"
          >
            {loading ? 'Submitting...' : 'Submit request'}
          </button>
        </form>
      )}
    </main>
  );
}
