import { useEffect, useState } from 'react';
import { Link, NavLink, Navigate, useLocation, useNavigate } from 'react-router-dom';
import { apiFetch } from '../api/client';
import { useAuth } from '../auth/useAuth';
import './inbox.css';
type Notice = {
  id: number;
  eventId: number | null;
  subject: string;
  body: string;
  createdAt: string;
  isRead: boolean;
};
type Page = { items: Notice[]; total: number; unreadCount: number; pageSize: number };
const root = '/api/notifications';
const changed = 'campus-inbox-updated';
const date = new Intl.DateTimeFormat('en-GB', {
  dateStyle: 'medium',
  timeStyle: 'short',
  timeZone: 'Asia/Ho_Chi_Minh',
});
export function InboxLink() {
  const [count, setCount] = useState(0);
  const { pathname } = useLocation();
  useEffect(() => {
    let ctl: AbortController | undefined;
    function update() {
      ctl?.abort();
      ctl = new AbortController();
      const { signal } = ctl;
      apiFetch<Page>(root + '?page=1&pageSize=1', { signal })
        .then((page) => {
          if (!signal.aborted) setCount(page.unreadCount);
        })
        .catch(() => {
          if (!signal.aborted) setCount(0);
        });
    }
    update();
    window.addEventListener(changed, update);
    return () => {
      ctl?.abort();
      window.removeEventListener(changed, update);
    };
  }, [pathname]);
  return (
    <NavLink to="/notifications" className="inbox-link">
      <svg
        width="20"
        height="20"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        aria-hidden="true"
      >
        <path d="M4 17h16l-2-4V9a6 6 0 0 0-12 0v4zM10 20q2 3 4 0" />
      </svg>
      Notifications {count > 0 && <span aria-label={count + ' unread'}>{count}</span>}
    </NavLink>
  );
}
export function Inbox() {
  const { user, loading } = useAuth();
  if (loading) return <p>Loading…</p>;
  return user ? (
    <Messages key={user.id} />
  ) : (
    <Navigate to="/login?returnTo=/notifications" replace />
  );
}
function Messages() {
  const navigate = useNavigate();
  const [page, setPage] = useState(1);
  const [list, setList] = useState<Page>();
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [revision, reload] = useState(0);
  function load(next = page) {
    setList(undefined);
    setPage(next);
    setError('');
    reload((x) => x + 1);
  }
  useEffect(() => {
    const ctrl = new AbortController();
    apiFetch<Page>(root + '?page=' + page + '&pageSize=10', { signal: ctrl.signal })
      .then((r) => {
        if (!ctrl.signal.aborted) setList(r);
      })
      .catch(() => {
        if (!ctrl.signal.aborted) setError('Could not load notifications.');
      });
    return () => ctrl.abort();
  }, [revision, page]);
  async function read(item?: Notice) {
    setBusy(true);
    setError('');
    try {
      if (!item?.isRead) {
        await apiFetch(root + (item ? '/' + item.id + '/read' : '/read-all'), { method: 'POST' });
        window.dispatchEvent(new Event(changed));
      }
      if (item?.eventId) navigate('/events/' + item.eventId);
      else load();
    } catch {
      setError('Could not mark as read. Try again.');
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="inbox">
      <div className="agenda-top">
        <h1>Notifications</h1>
        <Link to="/settings/notifications">Email preferences</Link>
      </div>
      {error && (
        <p role="alert">
          {error} <button onClick={() => load()}>Refresh</button>
        </p>
      )}
      {!list ? (
        !error && <p role="status">Loading notifications…</p>
      ) : (
        <>
          <div className="agenda-top">
            <strong>{list.unreadCount} unread</strong>
            <button disabled={!list.unreadCount || busy} onClick={() => void read()}>
              Mark all as read
            </button>
          </div>
          {!list.items.length && <p className="empty-list">No notifications yet.</p>}
          {list.items.map((item) => (
            <article key={item.id} className={item.isRead ? '' : 'unread'}>
              <time dateTime={item.createdAt}>{date.format(new Date(item.createdAt))} · UTC+7</time>
              <h2>
                {!item.isRead && <span>New</span>}
                {item.subject}
              </h2>
              <p>{item.body}</p>
              {(item.eventId !== null || !item.isRead) && (
                <button disabled={busy} onClick={() => void read(item)}>
                  {item.eventId !== null ? 'View event' : 'Mark as read'}
                </button>
              )}
            </article>
          ))}
          {list.total > list.pageSize && (
            <nav className="roster-pages">
              <button disabled={busy || page === 1} onClick={() => load(page - 1)}>
                Previous
              </button>
              Page {page}
              <button
                disabled={busy || page * list.pageSize >= list.total}
                onClick={() => load(page + 1)}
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
