import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';

import { ApiError, apiFetch } from '../api/client';
import { getToken } from '../api/tokenStorage';
import { RegistrationPanel } from '../registrations/RegistrationPanel';
import { FollowButton } from './FollowButton';
import { SaveToTodoButton } from '../todos/SaveToTodoButton';
import type { EventDetail } from './types';

const dateTime = new Intl.DateTimeFormat('en-GB', {
  dateStyle: 'medium',
  timeStyle: 'short',
  timeZone: 'Asia/Ho_Chi_Minh',
});

function formatTime(iso: string): string {
  return dateTime.format(new Date(iso));
}

export function EventDetailPage() {
  const { eventId } = useParams();
  return <EventDetailView key={eventId} id={eventId ?? ''} />;
}

function EventDetailView({ id }: { id: string }) {
  const [event, setEvent] = useState<EventDetail>();
  const [problem, setProblem] = useState('');
  const [version, setVersion] = useState(0);

  useEffect(() => {
    const ctl = new AbortController();
    apiFetch<EventDetail>('/api/events/' + encodeURIComponent(id), { signal: ctl.signal })
      .then((data) => {
        if (!ctl.signal.aborted) setEvent(data);
      })
      .catch((err) => {
        if (ctl.signal.aborted) return;
        setProblem(
          err instanceof ApiError && err.status === 404
            ? 'This event does not exist or is not available.'
            : 'Could not load the event. Please try again.',
        );
      });
    return () => ctl.abort();
  }, [id, version]);

  if (problem) {
    return (
      <main className="mx-auto max-w-3xl p-6">
        <p role="alert" className="text-red-700">
          {problem}
        </p>
        <Link to="/events" className="mt-4 inline-block underline">
          Back to events
        </Link>
      </main>
    );
  }
  if (!event) return <p className="p-6">Loading…</p>;

  const cancelled = event.status === 'Cancelled';
  return (
    <main className="event">
      <article>
        <Link to="/events" className="back-home">
          ← Back to events
        </Link>
        <img
          src={
            event.image_url && /^https?:\/\//.test(event.image_url)
              ? event.image_url
              : '/campus.svg'
          }
          onError={({ currentTarget }) => {
            if (currentTarget.getAttribute('src') !== '/campus.svg') {
              currentTarget.src = '/campus.svg';
            }
          }}
          alt=""
          className="h-56 object-cover"
        />
        <h1 className="text-2xl font-semibold">{event.title}</h1>
        {cancelled && (
          <p role="status" className="rounded-lg border border-red-300 p-3 text-red-700">
            This event was cancelled.
            {event.cancellation_reason ? ' Reason: ' + event.cancellation_reason : ''}
          </p>
        )}
        <dl className="space-y-1 text-sm">
          <div>
            <dt className="inline font-medium">When: </dt>
            <dd className="inline">
              {formatTime(event.starts_at)} to {formatTime(event.ends_at)}
            </dd>
          </div>
          <div>
            <dt className="inline font-medium">Where: </dt>
            <dd className="inline">{event.location}</dd>
          </div>
          <div>
            <dt className="inline font-medium">Seats: </dt>
            <dd className="inline">
              {event.registered_count} of {event.capacity} registered, {event.remaining_seats} left
            </dd>
          </div>
          <div>
            <dt className="inline font-medium">Registration closes: </dt>
            <dd className="inline">{formatTime(event.cutoff_at)}</dd>
          </div>
        </dl>
        {event.tags.length > 0 && (
          <ul aria-label="Tags" className="flex flex-wrap gap-2 text-sm">
            {event.tags.map((tag) => (
              <li key={tag.id} className="rounded-full bg-slate-100 px-3 py-1">
                {tag.name}
              </li>
            ))}
          </ul>
        )}
        <p className="whitespace-pre-line">{event.description}</p>
      </article>
      {event.status === 'Published' && (
        <aside>
          <RegistrationPanel event={event} onChanged={() => setVersion((v) => v + 1)} />

          <FollowButton
            key={event.owner_id + ':' + event.is_following_organizer}
            organizerId={event.owner_id}
            initiallyFollowing={event.is_following_organizer}
          />
          {getToken() !== null && (
            <section aria-label="Study Corner" className="space-y-2">
              <SaveToTodoButton eventId={event.id} eventTitle={event.title} />
              <Link to="/student/todos" className="text-sm underline">
                Open my To-Do list
              </Link>
            </section>
          )}
        </aside>
      )}
    </main>
  );
}
