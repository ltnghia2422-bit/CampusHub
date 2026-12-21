import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import { ApiError, apiFetch } from '../api/client';
import { getToken } from '../api/tokenStorage';
import type { EventDetail } from '../events/types';
import { STATUS_TEXT, type Outcome, type RegistrationAction, type ResultState } from './status';

const control = 'rounded-lg border border-slate-300 px-3 py-2 disabled:opacity-50';

export function RegistrationPanel({
  event,
  expectedCycle,
  onChanged,
}: {
  event: EventDetail;
  expectedCycle?: number;
  onChanged: () => void;
}) {
  const navigate = useNavigate();
  const [confirming, setConfirming] = useState<'cancel' | 'withdraw_pending'>();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const base = '/api/registrations/events/' + event.id;
  const resultPath = '/events/' + event.id + '/result';
  const mine = event.my_participation;
  const actions = event.allowed_actions;

  if (getToken() === null) {
    const back = encodeURIComponent('/events/' + event.id);
    return (
      <p>
        <Link to={'/login?returnTo=' + back} className="underline">
          Sign in
        </Link>{' '}
        to register for this event.
      </p>
    );
  }

  async function run(action: RegistrationAction) {
    let moved = false;
    setBusy(true);
    setError('');
    setMessage('');
    setConfirming(undefined);
    try {
      if (action === 'register') {
        const outcome = await apiFetch<Outcome>(base, { method: 'POST' });
        moved = true;
        navigate(resultPath, { state: { action, outcome } satisfies ResultState });
      } else {
        const outcome = await apiFetch<Outcome>(base + '/cancel', {
          method: 'POST',
          json: { expectedCycle: expectedCycle ?? mine?.cycle_no },
        });
        moved = true;
        navigate(resultPath, { state: { action, outcome } satisfies ResultState });
      }
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        setError(err.message + ' The status below was refreshed.');
      } else if (err instanceof ApiError && err.status === 403) {
        setError('Your account cannot register for events.');
      } else if (err instanceof ApiError && err.status === 404) {
        setError('This event is no longer available.');
      } else if (err instanceof ApiError && err.status === 0) {
        setError('Connection lost. The status below was reloaded; check it before trying again.');
      } else {
        setError('Could not complete the action. The status below was reloaded.');
      }
    } finally {
      if (!moved) {
        setBusy(false);
        onChanged();
      }
    }
  }

  return (
    <section aria-label="Registration" className="space-y-2 rounded-lg border p-4">
      <h2 className="text-lg font-semibold">Registration</h2>
      {mine && <p>{STATUS_TEXT[mine.status] ?? mine.status}</p>}
      {message && (
        <p role="status" className="text-green-800">
          {message}
        </p>
      )}
      {error && (
        <p role="alert" className="text-red-700">
          {error}
        </p>
      )}
      {actions.length === 0 && <p className="text-sm">No registration actions are available.</p>}
      {actions.includes('register') && (
        <button
          type="button"
          className="primary"
          disabled={busy}
          onClick={() => void run('register')}
        >
          Register
        </button>
      )}
      {(actions.includes('cancel') || actions.includes('withdraw_pending')) &&
        (confirming ? (
          <div className="space-y-2">
            <p>
              {confirming === 'cancel'
                ? 'Cancel your registration? Your seat may go to someone else.'
                : 'Withdraw your pending request?'}
            </p>
            <div className="flex gap-2">
              <button
                type="button"
                className={control}
                disabled={busy}
                onClick={() => void run(confirming)}
              >
                {confirming === 'cancel' ? 'Yes, cancel registration' : 'Yes, withdraw request'}
              </button>
              <button
                type="button"
                className={control}
                disabled={busy}
                onClick={() => setConfirming(undefined)}
              >
                Keep it
              </button>
            </div>
          </div>
        ) : (
          <button
            type="button"
            className={control}
            disabled={busy}
            onClick={() =>
              setConfirming(actions.includes('cancel') ? 'cancel' : 'withdraw_pending')
            }
          >
            {actions.includes('cancel') ? 'Cancel registration' : 'Withdraw request'}
          </button>
        ))}
    </section>
  );
}
