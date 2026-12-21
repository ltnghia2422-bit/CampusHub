import { useEffect, useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { apiFetch, ApiError } from '../api/client';
import { useAuth } from '../auth/useAuth';
import './organizer.css';

const root = '/api/organizer/events';
const states = {
  Draft: 'Draft',
  PendingApproval: 'Pending approval',
  Published: 'Published',
  Rejected: 'Rejected',
  Cancelled: 'Cancelled',
};
const date = new Intl.DateTimeFormat('en-GB', {
  dateStyle: 'medium',
  timeStyle: 'short',
  timeZone: 'Asia/Ho_Chi_Minh',
});
type Row = {
  id: number;
  version: number;
  title: string;
  starts_at: string;
  location: string;
  registered_count: number;
  capacity: number;
  status: keyof typeof states;
  can_manage: boolean;
  latest_review: { kind: string; status: string; decision_note: string | null } | null;
  cancellation_reason: string | null;
};
type List = { items: Row[]; is_read_only: boolean };
type Action = 'submit' | 'cancel' | 'delete';
const verbs = { submit: 'Submit for review', cancel: 'Cancel event', delete: 'Delete draft' };
function Actions({ row, reload }: { row: Row; reload: (message: string) => void }) {
  const [action, choose] = useState<Action>();
  const [reason, setReason] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const draft = row.status === 'Draft',
    published = row.status === 'Published';
  const pending = ['PendingReview', 'InReview'].includes(row.latest_review?.status ?? '');
  async function run(which: Action) {
    setBusy(true);
    setError('');
    try {
      const url = root + '/' + row.id;
      if (which === 'delete') await apiFetch(url, { method: 'DELETE' });
      else
        await apiFetch(url + '/' + which, {
          method: 'POST',
          json: which === 'submit' ? { expected_version: row.version } : { reason: reason.trim() },
        });
      reload(
        which === 'submit'
          ? 'Submitted for review.'
          : which === 'delete'
            ? 'Draft deleted.'
            : 'Event cancelled.',
      );
    } catch (e) {
      setError(
        e instanceof ApiError
          ? e.message
          : 'Could not confirm the change. Refresh to check the event.',
      );
      setBusy(false);
    }
  }
  if (action)
    return (
      <div className="decision">
        <strong>{verbs[action]}?</strong>
        {action === 'cancel' && (
          <label>
            Reason for participants
            <textarea maxLength={1000} onChange={(e) => setReason(e.target.value)} value={reason} />
          </label>
        )}
        {action === 'delete' && <p>This permanently removes the draft.</p>}
        {error && <p role="alert">{error}</p>}
        <div className="tools">
          <button
            disabled={busy || (action === 'cancel' && !reason.trim())}
            className="primary"
            onClick={() => void run(action)}
          >
            Confirm
          </button>
          <button
            disabled={busy}
            onClick={() => {
              choose(undefined);
              setError('');
              setReason('');
            }}
          >
            Go back
          </button>
        </div>
      </div>
    );
  return (
    <div className="tools">
      {published && (
        <>
          <Link to={'/organizer/events/' + row.id + '/stats'}>Statistics</Link>
          <Link to={'/organizer/events/' + row.id + '/attendance'}>Attendance</Link>
          <Link to={'/organizer/events/' + row.id + '/registrants'}>Registrants</Link>
        </>
      )}
      {(draft || row.status === 'Rejected' || (published && !pending)) && (
        <Link to={'/organizer/events' + '/' + row.id + '/edit'}>Edit event</Link>
      )}
      {published && pending && <span>Revision pending</span>}
      {(draft || row.status === 'Rejected') && (
        <button onClick={() => choose('submit')}>Submit for review</button>
      )}
      {draft && <button onClick={() => choose('delete')}>Delete draft</button>}
      {published && <button onClick={() => choose('cancel')}>Cancel event</button>}
    </div>
  );
}
function Dashboard() {
  const [data, setData] = useState<List>();
  const [filter, setFilter] = useState('');
  const [message, setMessage] = useState('');
  const [problem, setProblem] = useState('');
  const [version, setVersion] = useState(0);
  function reload(note = '') {
    setData(undefined);
    setProblem('');
    setMessage(note);
    setVersion((v) => v + 1);
  }
  useEffect(() => {
    const ctrl = new AbortController();
    apiFetch<List>(root, { signal: ctrl.signal })
      .then((result) => {
        if (!ctrl.signal.aborted) setData(result);
      })
      .catch((err) => {
        if (!ctrl.signal.aborted)
          setProblem(
            err instanceof ApiError && err.status === 403
              ? 'No organizer access or previously owned events.'
              : 'Could not load your events.',
          );
      });
    return () => ctrl.abort();
  }, [version]);
  const rows = data?.items.filter((row) => !filter || row.status === filter);
  return (
    <main className="organizer">
      <div className="agenda-top">
        <h1>Manage events</h1>
        {data && !data.is_read_only && (
          <Link className="primary" to="/organizer/events/new">
            Create event
          </Link>
        )}
        <button onClick={() => reload()}>Refresh</button>
      </div>
      <div className="tools">
        <label>
          Event status{' '}
          <select value={filter} onChange={(e) => setFilter(e.target.value)}>
            <option value="">All events</option>
            {Object.entries(states).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
      </div>
      {problem && <p role="alert">{problem}</p>}
      {message && <p role="status">{message}</p>}
      {data?.is_read_only && <p>Read only · Your organizer access is no longer active.</p>}
      {!data && !problem && <p>Loading events…</p>}
      {rows?.length === 0 && <p className="empty-list">No events in this view.</p>}
      {rows?.map((row) => (
        <article key={row.id}>
          <div className="agenda-top">
            <h2>
              {row.status === 'Published' ? (
                <Link to={'/events/' + row.id}>{row.title}</Link>
              ) : (
                row.title
              )}
            </h2>
            <span className="seat-label">{states[row.status]}</span>
          </div>
          <p>
            {date.format(new Date(row.starts_at))} · UTC+7 · {row.location} · {row.registered_count}{' '}
            / {row.capacity} registered
          </p>
          {row.latest_review?.decision_note && (
            <p>Review note · {row.latest_review.decision_note}</p>
          )}
          {row.cancellation_reason && <p>Cancellation · {row.cancellation_reason}</p>}
          {!data?.is_read_only && row.can_manage && <Actions row={row} reload={reload} />}
        </article>
      ))}
    </main>
  );
}
export function OrganizerEvents() {
  const { user, loading } = useAuth();
  if (loading) return <p>Loading…</p>;
  return user ? (
    <Dashboard key={user.id} />
  ) : (
    <Navigate replace to="/login?returnTo=/organizer/events" />
  );
}
