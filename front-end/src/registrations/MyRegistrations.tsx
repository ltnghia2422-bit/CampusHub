import { useEffect, useState } from 'react';
import { Link, Navigate } from 'react-router-dom';
import { ApiError, apiFetch } from '../api/client';
import { useAuth } from '../auth/useAuth';
import type { EventDetail } from '../events/types';
import { RegistrationPanel } from './RegistrationPanel';
import { STATUS_TEXT } from './status';
type Change = { changeNo: number; cycleNo: number; toStatus: string; occurredAt: string };
type Registration = {
  eventId: number;
  title: string;
  location: string;
  startsAt: string;
  endsAt: string;
  cycleNo: number;
  status: string;
  cancellationReason: string | null;
  cancelledAt: string | null;
  history: Change[];
};
type HistoryPage = { items: Registration[]; page: number; pageSize: number; total: number };
const dates = new Intl.DateTimeFormat('en-GB', {
  dateStyle: 'medium',
  timeStyle: 'short',
  timeZone: 'Asia/Ho_Chi_Minh',
});
const when = (value: string) => dates.format(new Date(value));
const labels: Record<string, string> = {
  Registered: 'Registered',
  PendingConfirmation: 'Pending confirmation',
  CancelledByUser: 'Cancelled by you',
  CancelledByOrganizer: 'Cancelled by organizer',
  RejectedFull: 'Full',
};

function Manage({ row, refresh }: { row: Registration; refresh: () => void }) {
  const [detail, setDetail] = useState<EventDetail>();
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(false);
  async function check() {
    setLoading(true);
    setMessage('');
    try {
      const event = await apiFetch<EventDetail>('/api/events/' + row.eventId);
      if (
        event.my_participation?.cycle_no !== row.cycleNo ||
        event.my_participation.status !== row.status
      ) {
        setMessage('This registration changed. Refresh before continuing.');
      } else if (
        !event.allowed_actions.some(
          (action) => action === 'cancel' || action === 'withdraw_pending',
        )
      ) {
        setMessage('No changes are available for this registration.');
      } else setDetail(event);
    } catch {
      setMessage('Could not check available actions. Try again.');
    } finally {
      setLoading(false);
    }
  }
  if (detail)
    return <RegistrationPanel event={detail} expectedCycle={row.cycleNo} onChanged={refresh} />;
  return (
    <div>
      <button disabled={loading} onClick={() => void check()}>
        {loading ? 'Checking…' : 'Manage registration'}
      </button>
      {message && <p role="status">{message}</p>}
    </div>
  );
}

function History() {
  const [page, setPage] = useState(1);
  const [version, setVersion] = useState(0);
  const [data, setData] = useState<HistoryPage>();
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  function reload(next = page, warning = '') {
    setNotice(warning);
    setData(undefined);
    setError('');
    setPage(next);
    setVersion((v) => v + 1);
  }
  useEffect(() => {
    const c = new AbortController();
    apiFetch<HistoryPage>('/api/registrations/me?page=' + page, { signal: c.signal })
      .then((result) => {
        if (!c.signal.aborted) setData(result);
      })
      .catch((err) => {
        if (!c.signal.aborted)
          setError(
            err instanceof ApiError && err.status === 403
              ? 'An active account with a student ID is required.'
              : 'Could not load registrations. Please try again.',
          );
      });
    return () => c.abort();
  }, [page, version]);
  return (
    <main className="my-events">
      <div className="agenda-top">
        <h1>My registrations</h1>
        <button onClick={() => reload()} disabled={!error && !data}>
          Refresh
        </button>
      </div>
      <p>Vietnam time · UTC+7</p>
      {notice && <p role="alert">{notice}</p>}
      {error ? (
        <p role="alert">{error}</p>
      ) : !data ? (
        <p role="status">Loading registrations…</p>
      ) : (
        <>
          {data.items.length === 0 && (
            <p className="empty-list">
              No registrations here. <Link to="/events">Browse events</Link>
            </p>
          )}
          {data.items.map((row) => (
            <article key={row.eventId}>
              <div className="agenda-top">
                <h2>
                  <Link to={'/events/' + row.eventId}>{row.title}</Link>
                </h2>
                <span className="seat-label">{labels[row.status] ?? row.status}</span>
              </div>
              <p>
                {when(row.startsAt)} – {when(row.endsAt)} · {row.location}
              </p>
              <p>{STATUS_TEXT[row.status]}</p>
              {row.status === 'CancelledByOrganizer' && (
                <p>
                  {row.cancellationReason} {row.cancelledAt && when(row.cancelledAt)}
                </p>
              )}
              <details>
                <summary>Registration history</summary>
                <ol>
                  {row.history.map((change) => (
                    <li key={change.changeNo}>
                      Cycle {change.cycleNo} · {when(change.occurredAt)} ·{' '}
                      {labels[change.toStatus] ?? change.toStatus}
                    </li>
                  ))}
                </ol>
              </details>
              {(row.status === 'Registered' || row.status === 'PendingConfirmation') && (
                <Manage
                  row={row}
                  refresh={() =>
                    reload(
                      page,
                      'The change could not be confirmed. Check the latest status before retrying.',
                    )
                  }
                />
              )}
            </article>
          ))}
          {data.total > data.pageSize && (
            <nav className="roster-pages" aria-label="History pages">
              <button disabled={page === 1} onClick={() => reload(page - 1)}>
                Previous
              </button>
              Page {page} of {Math.ceil(data.total / data.pageSize)}
              <button
                disabled={page * data.pageSize >= data.total}
                onClick={() => reload(page + 1)}
              >
                Next
              </button>
            </nav>
          )}
        </>
      )}
    </main>
  );
}
export function MyRegistrations() {
  const { user, loading } = useAuth();
  if (loading) return <p>Loading…</p>;
  if (!user) return <Navigate replace to="/login?returnTo=/registrations" />;
  if (!user.mssv)
    return (
      <main>
        <h1>My registrations</h1>
        <p>An assigned student ID is required. Check individual requests on the event page.</p>
        <Link to="/events">Browse events</Link>
      </main>
    );
  return <History key={user.id} />;
}
