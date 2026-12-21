import { useRef, useState, type FormEvent } from 'react';

import { ApiError, apiFetch } from '../api/client';

const control = 'rounded-lg border border-slate-300 px-3 py-2 disabled:opacity-50';
const SUBJECT_MAX = 120;
const BODY_MAX = 2000;

// One form for both notices: an Organizer to the Registered participants of one event
// (UC-15) and an Admin to every Active account (UC-16).
export function NoticeForm({
  endpoint,
  heading,
  audience,
}: {
  endpoint: string;
  heading: string;
  audience: string;
}) {
  const [subject, setSubject] = useState('');
  const [body, setBody] = useState('');
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [sent, setSent] = useState<number>();
  // The same key is reused when the person retries the same text after a failure, so a
  // notice whose answer was lost is not delivered twice; any edit makes a new one.
  const key = useRef<string | null>(null);

  function edit(change: () => void) {
    key.current = null;
    setSent(undefined);
    setError('');
    change();
  }

  function review(e: FormEvent) {
    e.preventDefault();
    setSent(undefined);
    if (!subject.trim()) setError('Enter a subject.');
    else if (!body.trim()) setError('Enter a message.');
    else {
      setError('');
      setConfirming(true);
    }
  }

  async function send() {
    key.current ??= crypto.randomUUID();
    setBusy(true);
    setError('');
    try {
      const result = await apiFetch<{ recipientCount: number }>(endpoint, {
        method: 'POST',
        headers: { 'Idempotency-Key': key.current },
        json: { subject: subject.trim(), body: body.trim() },
      });
      setSent(result.recipientCount);
      key.current = null;

      if (result.recipientCount > 0) {
        setSubject('');
        setBody('');
      }
    } catch (err) {
      if (err instanceof ApiError && (err.status === 409 || err.status === 422)) {
        setError(err.message);
      } else if (err instanceof ApiError && err.status === 403) {
        setError('You do not have permission to send this notice.');
      } else if (err instanceof ApiError && err.status === 404) {
        setError('This event is no longer available.');
      } else {
        setError('Could not confirm that the notice was sent. Send it again to retry safely.');
      }
    } finally {
      setBusy(false);
      setConfirming(false);
    }
  }

  return (
    <section aria-label={heading} className="space-y-3 rounded-lg border p-4">
      <h2 className="text-lg font-semibold">{heading}</h2>
      {sent !== undefined && (
        <p role="status" className={sent === 0 ? 'text-amber-700' : 'text-green-800'}>
          {sent === 0
            ? 'There are no recipients. The notice was not sent.'
            : `Notice sent to ${sent} ${sent === 1 ? 'recipient' : 'recipients'}.`}
        </p>
      )}
      {error && (
        <p role="alert" className="text-red-700">
          {error}
        </p>
      )}
      {confirming ? (
        <div className="space-y-3">
          <p>Send this notice to {audience}? It cannot be recalled.</p>
          <p className="font-medium">{subject.trim()}</p>
          <p className="whitespace-pre-line text-sm">{body.trim()}</p>
          <div className="flex gap-2">
            <button type="button" className={control} disabled={busy} onClick={() => void send()}>
              Confirm and send
            </button>
            <button
              type="button"
              className={control}
              disabled={busy}
              onClick={() => setConfirming(false)}
            >
              Back
            </button>
          </div>
        </div>
      ) : (
        <form onSubmit={review} className="space-y-3" noValidate>
          <div>
            <label htmlFor={heading + '-subject'} className="mb-1 block text-sm font-medium">
              Subject
            </label>
            <input
              id={heading + '-subject'}
              value={subject}
              maxLength={SUBJECT_MAX}
              onChange={(e) => edit(() => setSubject(e.target.value))}
              className={control + ' w-full'}
            />
            <p className="text-xs text-slate-600">
              {subject.length}/{SUBJECT_MAX}
            </p>
          </div>
          <div>
            <label htmlFor={heading + '-body'} className="mb-1 block text-sm font-medium">
              Message
            </label>
            <textarea
              id={heading + '-body'}
              value={body}
              maxLength={BODY_MAX}
              rows={5}
              onChange={(e) => edit(() => setBody(e.target.value))}
              className={control + ' w-full'}
            />
            <p className="text-xs text-slate-600">
              {body.length}/{BODY_MAX}
            </p>
          </div>
          <button type="submit" className={control}>
            Review notice
          </button>
        </form>
      )}
    </section>
  );
}
