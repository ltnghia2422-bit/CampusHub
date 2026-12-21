import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigationType, useParams } from 'react-router-dom';

import { ApiError, apiFetch } from '../api/client';
import type { EventDetail } from '../events/types';
import { STATUS_TEXT, type ResultState } from './status';

const dateTime = new Intl.DateTimeFormat('en-GB', { dateStyle: 'medium', timeStyle: 'short' });

function headline(state: ResultState): string {
  if (state.action === 'withdraw_pending') return 'Your request was withdrawn.';
  return STATUS_TEXT[state.outcome.status] ?? state.outcome.status;
}

export function RegistrationResultPage() {
  const { eventId } = useParams();
  const location = useLocation();
  // On reload or back/forward the history entry can outlive its registration.
  const navigation = useNavigationType();
  const state = navigation === 'PUSH' ? (location.state as ResultState | null) : null;
  const back = '/events/' + encodeURIComponent(eventId ?? '');

  return (
    <main className="mx-auto max-w-3xl space-y-4 p-6">
      <h1 className="text-2xl font-semibold">Registration result</h1>
      {state ? <FromOutcome state={state} /> : <FromServer id={eventId ?? ''} />}
      <Link to={back} className="inline-block underline">
        Back to the event
      </Link>
    </main>
  );
}

function FromOutcome({ state }: { state: ResultState }) {
  const { outcome } = state;
  return (
    <div className="space-y-2">
      <p role="status" className="text-lg">
        {headline(state)}
      </p>
      {outcome.status === 'PendingConfirmation' && (
        <p className="text-sm">
          A pending request does not reserve a seat. Check the event page for the latest status.
        </p>
      )}
      <p className="text-sm">Seats left: {outcome.remainingSeats}</p>
      <p className="text-sm">Updated: {dateTime.format(new Date(outcome.changedAt))}</p>
    </div>
  );
}

// Opened directly (for example after a reload): the server is the source of truth.
function FromServer({ id }: { id: string }) {
  const [event, setEvent] = useState<EventDetail>();
  const [problem, setProblem] = useState('');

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
            : 'Could not load your registration status.',
        );
      });
    return () => ctl.abort();
  }, [id]);

  if (problem)
    return (
      <p role="alert" className="text-red-700">
        {problem}
      </p>
    );
  if (!event) return <p>Loading…</p>;
  const mine = event.my_participation;
  return (
    <div className="space-y-2">
      <p role="status" className="text-lg">
        {mine
          ? (STATUS_TEXT[mine.status] ?? mine.status)
          : 'You have no registration for this event.'}
      </p>
      <p className="text-sm">Seats left: {event.remaining_seats}</p>
    </div>
  );
}
