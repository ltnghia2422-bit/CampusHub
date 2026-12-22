import { useState } from 'react';
import { Link, Navigate, useParams, useLocation } from 'react-router-dom';
import { useAuth } from '../auth/useAuth';
import { NoticeForm } from '../notifications/NoticeForm';
import { formatTime, Pager, usePage } from '../ui/Worklist';
const labels: Record<string, string> = {
  Registered: 'Registered',
  PendingConfirmation: 'Pending confirmation',
  RejectedFull: 'Rejected (full)',
  CancelledByUser: 'Cancelled by user',
  CancelledByOrganizer: 'Cancelled by organizer',
};
type Roster = {
  page: number;
  pageSize: number;
  total: number;
  items: {
    fullName: string;
    email: string;
    mssv: string | null;
    status: string;
    requestedAt: string;
    changedAt: string;
  }[];
  summary: {
    capacity: number;
    registered: number;
    pending: number;
    cancelledByUser: number;
    cancelledByOrganizer: number;
    rejectedFull: number;
  };
};
function List({ id }: { id: string }) {
  const [term, setTerm] = useState('');
  const [filter, setFilter] = useState({ q: '', status: '', page: 1 });
  const params = new URLSearchParams({ page: String(filter.page) });
  if (filter.q) params.set('q', filter.q);
  if (filter.status) params.set('status', filter.status);
  const { data, error, reload } = usePage<Roster>(
    '/api/registrations/events/' + id + '/registrants?' + params,
  );
  const s = data?.summary;
  return (
    <main className="worklist">
      <Link to="/organizer/events">← Manage events</Link>
      <div className="work-top">
        <h1>Registrant list</h1>
        <button onClick={reload}>Refresh</button>
      </div>
      <p>
        Event #{id} · <Link to={'/events/' + id}>View event</Link> ·{' '}
        <Link to={'/organizer/events/' + id + '/attendance'}>Attendance</Link>
      </p>
      {s && (
        <section aria-label="Event totals">
          <h2>All registrations</h2>
          <div className="work-top">
            <strong>
              {s.registered} / {s.capacity} registered
            </strong>
            <span>{s.pending} pending</span>
            <span>{s.cancelledByUser + s.cancelledByOrganizer} cancelled</span>
            <span>{s.rejectedFull} rejected (full)</span>
          </div>
        </section>
      )}
      <form
        className="work-top"
        onSubmit={(e) => {
          e.preventDefault();
          setFilter({ ...filter, q: term.trim(), page: 1 });
        }}
      >
        <label>
          Search registrants
          <input
            type="search"
            value={term}
            onChange={(e) => setTerm(e.target.value)}
            placeholder="Exact full name or MSSV"
          />
        </label>
        <label>
          Registration status
          <select
            value={filter.status}
            onChange={(e) => setFilter({ status: e.target.value, page: 1, q: term.trim() })}
          >
            <option value="">All statuses</option>
            {Object.entries(labels).map(([v, text]) => (
              <option key={v} value={v}>
                {text}
              </option>
            ))}
          </select>
        </label>
        <button className="work-primary">Search</button>
        <button
          type="button"
          onClick={() => {
            setTerm('');
            setFilter({ q: '', status: '', page: 1 });
          }}
        >
          Clear filters
        </button>
      </form>
      {error ? (
        <p role="alert">{error}</p>
      ) : !data ? (
        <p role="status">Loading registrants…</p>
      ) : (
        <>
          <p role="status">
            {data.total ? data.total + ' results' : 'No registrations match this view.'}
          </p>

          {s && s.registered > 0 ? (
            <NoticeForm
              endpoint={'/api/notifications/events/' + encodeURIComponent(id) + '/send'}
              heading="Send message to registered participants"
              audience="all Registered participants of this event, regardless of the current search filter or page"
            />
          ) : (
            <p role="status">There are no registered participants to notify.</p>
          )}

          {data.items.map((row) => (
            <article key={row.email} className="work-top">
              <div>
                <h2>{row.fullName}</h2>
                <p>
                  {row.email} · {row.mssv ?? 'No MSSV'}
                </p>
              </div>
              <div>
                <span className="work-badge">{labels[row.status] ?? row.status}</span>
                <p>
                  Requested {formatTime(row.requestedAt)}
                  <br />
                  Updated {formatTime(row.changedAt)}
                </p>
              </div>
            </article>
          ))}
          <Pager data={data} change={(page) => setFilter({ ...filter, page })} />
        </>
      )}
    </main>
  );
}
export function Registrants() {
  const { user, loading } = useAuth();
  const { eventId = '' } = useParams();
  const { pathname } = useLocation();
  if (loading) return <p>Loading…</p>;
  if (!user) return <Navigate replace to={'/login?returnTo=' + encodeURIComponent(pathname)} />;
  if (!user.canOrganize || !/^[1-9]\d*$/.test(eventId))
    return <p role="alert">Registrant list unavailable.</p>;
  return <List key={user.id + '-' + eventId} id={eventId} />;
}
