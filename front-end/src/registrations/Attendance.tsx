import { apiFetch, ApiError } from '../api/client';
import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { NoticeForm } from '../notifications/NoticeForm';

type Person = {
  userId: number;
  fullName: string;
  mssv: string | null;
  cycleNo: number;
  status: string;
  attendedAt: string | null;
};
type Roster = {
  items: Person[];
  title: string;
  total: number;
  registered: number;
  attendedCount: number;
  attendanceRate: number | null;
  pageSize: number;
};
const control = 'rounded-lg border border-slate-300 px-3 py-2 disabled:opacity-50';
const states: Record<string, string> = {
  Registered: 'Confirmed',
  PendingConfirmation: 'Pending',
  CancelledByOrganizer: 'Cancelled',
  CancelledByUser: 'Cancelled',
  RejectedFull: 'Full',
};

export function Attendance() {
  const { eventId } = useParams();
  return <Register key={eventId} id={eventId ?? ''} />;
}
function Register({ id }: { id: string }) {
  const [page, setPage] = useState(1);
  const [filter, setFilter] = useState('');
  const [query, setQuery] = useState('');
  const [data, setData] = useState<Roster>();
  const [busy, setBusy] = useState(false);
  const [version, setVersion] = useState(0);
  const [problem, setProblem] = useState('');
  const [message, setMessage] = useState('');
  const base = '/api/events/' + encodeURIComponent(id);
  useEffect(() => {
    const ctl = new AbortController();
    setProblem('');
    setData(undefined);
    const params = new URLSearchParams({ page: String(page), q: query });
    if (filter) params.set('attended', filter);
    apiFetch<Roster>(base + '/attendance?' + params, { signal: ctl.signal })
      .then((result) => {
        if (ctl.signal.aborted) return;
        if (page > 1 && !result.items.length) setPage(page - 1);
        else setData(result);
      })
      .catch((err) => {
        if (!ctl.signal.aborted)
          setProblem(
            err instanceof ApiError && err.status === 403
              ? 'Only the event owner can view this list.'
              : 'Could not load the participant list.',
          );
      });
    return () => ctl.abort();
  }, [base, filter, page, query, version]);
  async function toggle(p: Person) {
    setBusy(true);
    setMessage('');
    try {
      await apiFetch(base + '/participants/' + p.userId + '/attendance', {
        method: 'PATCH',
        json: { attended: !p.attendedAt, expectedCycle: p.cycleNo },
      });
      setMessage('Attendance updated.');
    } catch (err) {
      if (err instanceof ApiError && (err.status === 401 || err.status === 403)) {
        setProblem(
          err.status === 401
            ? 'Session expired. Please sign in again.'
            : 'You do not have permission to update attendance.',
        );
        return;
      }
      setMessage(
        err instanceof ApiError && err.status === 409
          ? 'Registration changed. Please check the participant list again.'
          : err instanceof ApiError && err.status
            ? 'Could not save attendance.'
            : 'Connection lost. Check the list before retrying.',
      );
    } finally {
      setBusy(false);
      setData(undefined);
    }
    setVersion((n) => n + 1);
  }
  return (
    <main className="mx-auto max-w-5xl space-y-5 p-5 text-slate-900">
      <p className="text-sm font-semibold text-teal-800">CampusHub / Attendance</p>
      <h1 className="text-3xl font-bold">{data?.title ?? 'Participant list'}</h1>
      {data && (
        <div className="rounded-2xl bg-teal-950 p-5 text-white">
          <div className="text-xl font-semibold">
            {data.attendedCount} / {data.registered} checked in
          </div>
          <p className="text-teal-100">
            {data.attendanceRate == null
              ? 'No attendance data yet'
              : 'Attendance rate: ' + data.attendanceRate + '%'}
          </p>
        </div>
      )}
      <NoticeForm
        endpoint={'/api/notifications/events/' + encodeURIComponent(id) + '/send'}
        heading="Message the registered participants"
        audience="everyone currently registered for this event"
      />
      <form
        className="flex flex-wrap gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          setQuery(String(new FormData(e.currentTarget).get('q') ?? '').trim());
          setPage(1);
        }}
      >
        <input
          className={control}
          name="q"
          aria-label="Full name or student ID"
          placeholder="Full name or student ID"
          maxLength={200}
          disabled={busy}
        />
        <button className={control} disabled={busy}>
          Search
        </button>
        <select
          aria-label="Filter attendance"
          className={control}
          value={filter}
          disabled={busy}
          onChange={(e) => {
            setFilter(e.target.value);
            setPage(1);
          }}
        >
          <option value="">All registrations</option>
          <option value="true">Checked in</option>
          <option value="false">Not checked in</option>
        </select>
      </form>
      <p role="status">{message}</p>
      {problem ? (
        <div role="alert">
          {problem}{' '}
          <button className={control} onClick={() => setVersion((n) => n + 1)}>
            Retry
          </button>
        </div>
      ) : !data ? (
        <p>Loading…</p>
      ) : (
        <>
          <div className="table-frame" tabIndex={0} role="region" aria-label="Participants table">
            <table className="w-full text-left">
              <thead>
                <tr className="bg-slate-100">
                  <th className="p-3">Participant</th>
                  <th>Registration</th>
                  <th>Attendance</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((p) => (
                  <tr key={p.userId} className="border-b border-slate-200">
                    <td data-label="Participant" className="p-3">
                      {p.fullName}
                      <div className="text-sm text-slate-600">{p.mssv}</div>
                    </td>
                    <td data-label="Registration">{states[p.status] ?? p.status}</td>
                    <td data-label="Attendance">
                      <input
                        type="checkbox"
                        className="size-5 accent-teal-700"
                        aria-label={'Check in ' + p.fullName}
                        checked={!!p.attendedAt}
                        disabled={busy || p.status !== 'Registered'}
                        onChange={() => void toggle(p)}
                      />
                      {p.attendedAt && (
                        <time dateTime={p.attendedAt} className="ml-2 text-sm">
                          {new Date(p.attendedAt).toLocaleString('en-GB', {
                            timeZone: 'Asia/Ho_Chi_Minh',
                          })}
                        </time>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {!data.items.length && <p>No matching participants.</p>}
          <div className="roster-pages">
            <button
              className={control}
              disabled={busy || page === 1}
              onClick={() => setPage(page - 1)}
            >
              Previous
            </button>
            <span>
              Page {page} · Results: {data.total}
            </span>
            <button
              className={control}
              disabled={busy || page * data.pageSize >= data.total}
              onClick={() => setPage(page + 1)}
            >
              Next
            </button>
          </div>
        </>
      )}
    </main>
  );
}
