import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiFetch } from '../api/client';
import type { EventDetail } from './types';

type Entry = Pick<
  EventDetail,
  'id' | 'title' | 'location' | 'starts_at' | 'status' | 'registered_count' | 'capacity'
>;
type Response = { items: Entry[]; total_pages?: number };
const options = { timeZone: 'Asia/Ho_Chi_Minh' } as const;
const date = new Intl.DateTimeFormat('en-GB', { ...options, day: '2-digit', month: 'short' });
const time = new Intl.DateTimeFormat('en-GB', { ...options, hour: '2-digit', minute: '2-digit' });

export function EventAgenda({
  organizer,
  filters = '',
  initialPage = 1,
  onPage,
}: {
  organizer: boolean;
  filters?: string;
  initialPage?: number;
  onPage?: (page: number) => void;
}) {
  const [page, setPage] = useState(initialPage);
  const [retry, setRetry] = useState(0);
  const [response, setResponse] = useState<Response>();
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    const url = organizer
      ? '/api/organizer/events'
      : '/api/events?page=' + page + (filters ? '&' + filters : '');
    apiFetch<Response>(url, { signal: controller.signal })
      .then((data) => {
        if (!controller.signal.aborted) setResponse(data);
      })
      .catch(() => {
        if (!controller.signal.aborted) setFailed(true);
      });
    return () => controller.abort();
  }, [organizer, page, retry, filters]);
  function changePage(next: number) {
    if (onPage) {
      onPage(next);
      return;
    }
    setResponse(undefined);
    setPage(next);
  }
  return (
    <section className="agenda" aria-labelledby="agenda-title">
      <div className="agenda-top">
        <h2 id="agenda-title">{organizer ? 'Your events' : 'Campus events'}</h2>
        <span>Vietnam time · UTC+7</span>
      </div>
      {failed ? (
        <div role="alert">
          Could not load events.{' '}
          <button
            onClick={() => {
              setFailed(false);
              setRetry(retry + 1);
            }}
          >
            Try again
          </button>
        </div>
      ) : !response ? (
        <p role="status">Loading events…</p>
      ) : (
        <>
          {response.items.length === 0 && <p role="status">No events to show.</p>}
          <ul>
            {response.items.map((item) => {
              const start = new Date(item.starts_at);
              const [day, month] = date.format(start).split(' ');
              const published = item.status === 'Published';
              return (
                <li key={item.id}>
                  <time dateTime={item.starts_at}>
                    <span>{month}</span>
                    <b>{day}</b>
                  </time>
                  <div className="agenda-info">
                    {published ? (
                      <Link to={'/events/' + item.id}>{item.title}</Link>
                    ) : (
                      <strong>{item.title}</strong>
                    )}
                    <p>
                      {time.format(start)} · {item.location}
                    </p>
                  </div>
                  {organizer && published ? (
                    <div className="agenda-actions">
                      <Link to={`/organizer/events/${item.id}/stats`}>View stats</Link>
                      <Link to={`/organizer/events/${item.id}/attendance`}>Attendance</Link>
                    </div>
                  ) : (
                    <span className="seat-label">
                      {published
                        ? item.registered_count + ' / ' + item.capacity + ' registered'
                        : item.status}
                    </span>
                  )}
                </li>
              );
            })}
          </ul>
          {response.total_pages && response.total_pages > 1 ? (
            <nav aria-label="Event pages">
              <button disabled={page === 1} onClick={() => changePage(page - 1)}>
                Previous
              </button>
              <span>
                {page} / {response.total_pages}
              </span>
              <button disabled={page >= response.total_pages} onClick={() => changePage(page + 1)}>
                Next
              </button>
            </nav>
          ) : null}
        </>
      )}
    </section>
  );
}
