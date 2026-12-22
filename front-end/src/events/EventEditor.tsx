import { useEffect, useState, type FormEvent } from 'react';
import { Link, Navigate, useParams } from 'react-router-dom';
import { apiFetch, ApiError } from '../api/client';
import { useAuth } from '../auth/useAuth';
import type { EventDetail, Tag } from './types';
import './organizer.css';

const root = '/api/organizer/events';
const errorText = (error: unknown) =>
  error instanceof ApiError
    ? error.message
    : 'Could not complete the request. Check your events before retrying.';
function localTime(value?: string) {
  if (!value) return '';
  return new Date(new Date(value).getTime() + 7 * 3600000).toISOString().slice(0, 19);
}
function proposalError(value: string) {
  if (!value.trim()) return 'Enter a tag name.';
  if (value.trim().length > 64) return 'Tag names can contain up to 64 characters.';
  return '';
}
function SuggestTag() {
  const [name, setName] = useState('');
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState('');
  const [error, setError] = useState('');
  async function suggest() {
    setNote('');
    setError('');
    const invalid = proposalError(name);
    if (invalid) {
      setError(invalid);
      return;
    }
    setBusy(true);
    try {
      await apiFetch('/api/organizer/tag-requests', {
        method: 'POST',
        json: { proposed_name: name.trim() },
      });
      setName('');
      setNote('Tag proposed. It will be available after approval.');
    } catch (e) {
      setError(errorText(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <details>
      <summary>Suggest a new tag</summary>
      <label>
        Tag name
        <input
          value={name}
          disabled={busy}
          maxLength={64}
          onChange={(e) => setName(e.target.value)}
        />
      </label>
      <button type="button" disabled={busy} onClick={() => void suggest()}>
        Send suggestion
      </button>
      {note && <p role="status">{note}</p>}
      {error && <p role="alert">{error}</p>}
    </details>
  );
}
const requiredLabels = { title: 'Event title', location: 'Location', description: 'Description' };
type EditorData = { event?: EventDetail; tags: Tag[] };
function EventForm({ event, tags }: EditorData) {
  const [missing, setMissing] = useState('');
  function requiredText(name: keyof typeof requiredLabels) {
    const invalid = missing === name;
    return {
      name,
      required: true,
      'aria-invalid': invalid || undefined,
      'aria-describedby': invalid ? 'event-required-error' : undefined,
      onInvalid: (e: FormEvent<HTMLInputElement | HTMLTextAreaElement>) => {
        if (!e.currentTarget.validity.valueMissing) return;
        const first = e.currentTarget.form?.querySelector('input:invalid, textarea:invalid');
        if (first === e.currentTarget) {
          setMissing(name);
          setError(requiredLabels[name] + ' is required.');
        }
      },
      onChange: () => {
        if (invalid) {
          setMissing('');
          setError('');
        }
      },
    };
  }
  const [schedule, setSchedule] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [saved, setSaved] = useState('');
  const [confirm, setConfirm] = useState(false);
  const published = event?.status === 'Published';
  if (saved)
    return (
      <section className="decision">
        <h2 role="status">{saved}</h2>
        <p>
          {!published &&
            'Review the saved event on your dashboard before submitting it for approval.'}
        </p>
        <Link to="/organizer/events">Manage events</Link>
      </section>
    );
  async function save(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (busy) return;
    const form = e.currentTarget;
    const values = new FormData(form);
    const read = (name: string) => String(values.get(name) ?? '').trim();
    const title = read('title'),
      location = read('location'),
      description = read('description');
    const image = read('image_url');
    setError('');
    if (!title || !location || !description) {
      const name = !title ? 'title' : !location ? 'location' : 'description';
      setMissing(name);
      setError(requiredLabels[name] + ' is required.');
      form.querySelector<HTMLElement>('[name="' + name + '"]')?.focus();
      setSchedule(false);
      return;
    }
    if (image && !/^https?:\/\//i.test(image)) {
      setError('Use an HTTP or HTTPS banner URL.');
      setSchedule(false);
      return;
    }
    if (!schedule) {
      setSchedule(true);
      return;
    }
    const timestamp = (key: string) => read(key) + '+07:00';
    const start = timestamp('starts_at'),
      end = timestamp('ends_at');
    const cutoff = read('cutoff_at') ? timestamp('cutoff_at') : null;
    const lead = cutoff ? (Date.parse(start) - Date.parse(cutoff)) / 3600000 : 72;
    const capacity = Number(read('capacity'));
    if (!Number.isSafeInteger(capacity) || capacity < Math.max(1, event?.registered_count ?? 0)) {
      setError('Capacity must cover all current registrations.');
      return;
    }
    if (Date.parse(start) <= Date.now()) {
      setError('Start time must be in the future.');
      return;
    }
    if (Date.parse(end) <= Date.parse(start)) {
      setError('End time must be after start time.');
      return;
    }
    if (lead < 24 || lead > 168) {
      setError('Registration must close 24 to 168 hours before the event.');
      return;
    }
    if (published && !confirm) {
      setConfirm(true);
      return;
    }
    const payload = {
      title,
      description,
      location,
      image_url: image || null,
      capacity,
      starts_at: start,
      ends_at: end,
      cutoff_at: cutoff,
      tag_ids: values.getAll('tag').map(Number),
    };
    setBusy(true);
    try {
      if (event) {
        const result = await apiFetch<{ outcome: string }>(root + '/' + event.id, {
          method: 'PUT',
          json: { ...payload, expected_version: event.version },
        });
        setSaved(
          result.outcome === 'revision_created'
            ? 'Revision sent for review.'
            : result.outcome === 'no_op'
              ? 'No changes to save.'
              : 'Changes saved.',
        );
      } else {
        await apiFetch(root, { method: 'POST', json: payload });
        setSaved('Draft saved.');
      }
    } catch (err) {
      setError(errorText(err));
      setConfirm(false);
    } finally {
      setBusy(false);
    }
  }
  const options = [
    ...tags,
    ...(event?.tags ?? []).filter((t) => !tags.some((option) => option.id === t.id)),
  ];
  return (
    <form className="editor" onSubmit={save} onChange={() => setConfirm(false)}>
      <p>
        Step {schedule ? 2 : 1} of 2 · {schedule ? 'Schedule and seats' : 'Event details'}
      </p>
      <fieldset hidden={schedule} disabled={busy}>
        <label>
          Event title
          <input {...requiredText('title')} maxLength={200} defaultValue={event?.title} />
        </label>
        <label>
          Location
          <input {...requiredText('location')} maxLength={300} defaultValue={event?.location} />
        </label>
        <label>
          Description
          <textarea
            {...requiredText('description')}
            rows={4}
            maxLength={5000}
            defaultValue={event?.description}
          />
        </label>
        <label>
          Banner URL (optional)
          <input
            type="url"
            name="image_url"
            placeholder="https://"
            defaultValue={event?.image_url ?? ''}
          />
        </label>
        <fieldset>
          <legend>Approved tags</legend>
          <div className="tools">
            {options.map((t) => (
              <label key={t.id}>
                <input
                  type="checkbox"
                  name="tag"
                  value={t.id}
                  defaultChecked={event?.tags.some((tag) => tag.id === t.id)}
                />
                {t.name}
              </label>
            ))}
          </div>
        </fieldset>
        <SuggestTag />
      </fieldset>
      <fieldset hidden={!schedule} disabled={busy || !schedule}>
        <span>Vietnam time · UTC+7</span>
        <div className="schedule">
          <label>
            Start
            <input
              required
              type="datetime-local"
              step="1"
              name="starts_at"
              defaultValue={localTime(event?.starts_at)}
            />
          </label>
          <label>
            End
            <input
              required
              type="datetime-local"
              step="1"
              name="ends_at"
              defaultValue={localTime(event?.ends_at)}
            />
          </label>
          <label>
            Registration closes
            <input
              type="datetime-local"
              step="1"
              name="cutoff_at"
              defaultValue={localTime(event?.cutoff_at)}
            />
          </label>
          <label>
            Capacity
            <input
              type="number"
              min={Math.max(1, event?.registered_count ?? 0)}
              step="1"
              name="capacity"
              required
              defaultValue={event?.capacity}
            />
          </label>
        </div>
        <span>Leave the cutoff blank to close registration 72 hours before the event.</span>
      </fieldset>
      {error && (
        <p id="event-required-error" role="alert">
          {error}
        </p>
      )}
      {confirm && (
        <p role="status">
          Send this revision for approval? The current event stays published during review.
        </p>
      )}
      <div className="tools">
        {schedule && (
          <button
            type="button"
            disabled={busy}
            onClick={() => {
              setSchedule(false);
              setError('');
              setConfirm(false);
            }}
          >
            Back
          </button>
        )}
        <button type="submit" className="primary" disabled={busy}>
          {busy
            ? 'Saving…'
            : !schedule
              ? 'Next'
              : published
                ? confirm
                  ? 'Confirm revision'
                  : 'Review revision'
                : event
                  ? 'Save changes'
                  : 'Save draft'}
        </button>
      </div>
    </form>
  );
}
function Editor({ id }: { id?: string }) {
  const [data, setData] = useState<EditorData>();
  const [problem, setProblem] = useState('');
  useEffect(() => {
    const c = new AbortController();
    const options = { signal: c.signal };
    Promise.all([
      apiFetch<Tag[]>('/api/tags', options),
      id ? apiFetch<EventDetail>(root + '/' + encodeURIComponent(id), options) : undefined,
    ])
      .then(([tags, event]) => {
        if (!c.signal.aborted) setData({ tags, event });
      })
      .catch((err) => {
        if (!c.signal.aborted) setProblem(errorText(err));
      });
    return () => c.abort();
  }, [id]);
  return (
    <main className="organizer event-editor">
      <Link to="/organizer/events">← Manage events</Link>
      <h1>{id ? 'Edit event' : 'Create event'}</h1>
      {problem ? (
        <p role="alert">{problem}</p>
      ) : !data ? (
        <p>Loading…</p>
      ) : data.event && !['Draft', 'Rejected', 'Published'].includes(data.event.status) ? (
        <p>This event cannot be edited in its current state.</p>
      ) : (
        <EventForm {...data} />
      )}
    </main>
  );
}
export function EventEditor() {
  const { user, loading } = useAuth();
  const { eventId } = useParams();
  if (loading) return <p>Loading…</p>;
  if (!user) return <Navigate replace to="/login?returnTo=/organizer/events" />;
  if (!user.canOrganize)
    return (
      <main>
        <h1>Organizer access required</h1>
      </main>
    );
  return <Editor id={eventId} key={user.id + ':' + eventId} />;
}
