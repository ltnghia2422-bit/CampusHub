import { useState, useRef } from 'react';
import { Link, useParams, useLocation } from 'react-router-dom';
import { apiFetch, ApiError } from '../api/client';
import { usePage, formatTime } from '../ui/Worklist';
import { reviewLabel } from './reviewLabel';

type Snapshot = {
  title: string;
  description: string;
  location: string;
  capacity: number;
  startsAt: string;
  endsAt: string;
  cutoffAt: string;
  imageUrl: string | null;
  tags: { name: string }[];
};
type Detail = {
  id: number;
  version: number;
  eventStatus: string;
  status: string;
  kind: string;
  ownerName: string;
  ownerEmail: string;
  submittedAt: string;
  invalidatedAt: string | null;
  decisionNote: string | null;
  currentEvent: Snapshot;
  proposedEvent: Snapshot;
  history: {
    id: number;
    kind: string;
    status: string;
    submittedAt: string;
    reviewerName: string | null;
    decisionNote: string | null;
    invalidatedAt: string | null;
  }[];
};
function Summary({ event, title }: { event: Snapshot; title: string }) {
  return (
    <article>
      <span className="work-badge">{title}</span>
      <h2>{event.title}</h2>
      <p className="whitespace-pre-wrap">{event.description}</p>
      <p>
        {event.location} · {event.capacity} seats
      </p>
      <p>
        Starts {formatTime(event.startsAt)}
        <br />
        Ends {formatTime(event.endsAt)}
        <br />
        Registration closes {formatTime(event.cutoffAt)}
      </p>
      <p>{event.tags.map((t) => t.name).join(' · ') || 'No tags'}</p>
      {event.imageUrl && <p>Banner URL · {event.imageUrl}</p>}
    </article>
  );
}
function Decision({ data, reload }: { data: Detail; reload: () => void }) {
  const [note, setNote] = useState('');
  const [choice, setChoice] = useState<boolean>();
  const [busy, setBusy] = useState(false);
  const lock = useRef(false);
  const [error, setError] = useState('');
  async function save() {
    if (choice === undefined || !note.trim() || lock.current) return;
    lock.current = true;
    setBusy(true);
    try {
      await apiFetch('/api/admin/reviews/' + data.id + '/decision', {
        method: 'POST',
        json: { expectedVersion: data.version, approve: choice, note: note.trim() },
      });
      reload();
    } catch (e) {
      setError(
        e instanceof ApiError && e.status === 409
          ? 'The review changed or this decision is no longer valid. Refresh before deciding again.'
          : 'Could not confirm the decision. Refresh to check the latest status.',
      );
    } finally {
      setBusy(false);
    }
  }
  if (error)
    return (
      <section>
        <p role="alert">{error}</p>
        <button onClick={reload}>Refresh review</button>
      </section>
    );
  return (
    <section>
      <h2>{choice === undefined ? 'Decision' : choice ? 'Approve event' : 'Reject event'}</h2>
      {choice === undefined ? (
        <>
          <label>
            Decision note
            <textarea
              rows={3}
              required
              value={note}
              onChange={(e) => setNote(e.target.value)}
              aria-describedby="note-help"
              placeholder="Explain the decision to the organizer"
            />
          </label>
          <p id="note-help">A note is required for both approval and rejection.</p>
          <div className="work-top">
            <button disabled={!note.trim()} onClick={() => setChoice(false)}>
              Reject
            </button>
            <button
              className="work-primary"
              disabled={!note.trim()}
              onClick={() => setChoice(true)}
            >
              Approve
            </button>
          </div>
        </>
      ) : (
        <>
          <p>
            {choice ? 'Approve and publish' : 'Reject'} “{data.proposedEvent.title}”?
          </p>
          <p>{note}</p>
          <div className="work-top">
            <button disabled={busy} onClick={() => setChoice(undefined)}>
              Back
            </button>
            <button className="work-primary" disabled={busy} onClick={() => void save()}>
              {busy ? 'Saving…' : choice ? 'Confirm approval' : 'Confirm rejection'}
            </button>
          </div>
        </>
      )}
    </section>
  );
}
function Review({ id }: { id: string }) {
  const { data, error, reload } = usePage<Detail>('/api/admin/reviews/' + id);
  const { search } = useLocation();
  return (
    <main className="worklist">
      <Link to={'/admin/reviews' + search}>← Approval queue</Link>
      <h1>
        {data?.status === 'Approved'
          ? 'Event approved'
          : data?.status === 'Rejected'
            ? 'Event rejected'
            : 'Event review'}
      </h1>
      {error ? (
        <>
          <p role="alert">{error}</p>
          <button onClick={reload}>Refresh</button>
        </>
      ) : !data ? (
        <p role="status">Loading review…</p>
      ) : (
        <>
          <p role="status">
            <span className="work-badge">
              {data.invalidatedAt ? 'Invalidated' : reviewLabel(data.status)}
            </span>{' '}
            {reviewLabel(data.kind)} · {data.ownerName} ({data.ownerEmail}) ·{' '}
            {formatTime(data.submittedAt)}
          </p>
          <p>
            Event status ·{' '}
            {data.eventStatus === 'PendingApproval' ? 'Pending approval' : data.eventStatus}
          </p>
          {data.decisionNote && <p>Decision note · {data.decisionNote}</p>}
          <div className={data.kind === 'PublishedRevision' ? 'grid gap-x-4 md:grid-cols-2' : ''}>
            {data.kind === 'PublishedRevision' && (
              <Summary title="Current event" event={data.currentEvent} />
            )}
            <Summary title="Submitted event" event={data.proposedEvent} />
          </div>
          {data.history.length > 0 && (
            <section>
              <h2>Review history</h2>
              {data.history.map((h) => (
                <p key={h.id}>
                  {formatTime(h.submittedAt)} · {reviewLabel(h.kind)} ·{' '}
                  {h.invalidatedAt ? 'Invalidated' : reviewLabel(h.status)} {h.reviewerName}{' '}
                  {h.decisionNote}
                </p>
              ))}
            </section>
          )}
          {!data.invalidatedAt && ['PendingReview', 'InReview'].includes(data.status) && (
            <Decision data={data} reload={reload} />
          )}
        </>
      )}
    </main>
  );
}
export function ReviewDetail() {
  const { reviewId = '' } = useParams();
  return /^[1-9]\d*$/.test(reviewId) ? (
    <Review key={reviewId} id={reviewId} />
  ) : (
    <p role="alert">Invalid review.</p>
  );
}
