import { useEffect, useState, type FormEvent } from 'react';

import { ApiError, apiFetch } from '../api/client';
import type { AdminTag, TagRequest } from './types';

const control = 'rounded-lg border border-slate-300 px-3 py-2 disabled:opacity-50';

function failure(err: unknown, fallback: string): string {
  if (err instanceof ApiError && (err.status === 409 || err.status === 422)) return err.message;
  if (err instanceof ApiError && err.status === 403) return 'Only administrators can manage tags.';
  if (err instanceof ApiError && err.status === 404)
    return 'This tag or proposal no longer exists.';
  return fallback;
}

export function TagsTab() {
  const [tags, setTags] = useState<AdminTag[]>([]);
  const [proposals, setProposals] = useState<TagRequest[]>([]);
  const [version, setVersion] = useState(0);
  const [problem, setProblem] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [newName, setNewName] = useState('');
  const [renaming, setRenaming] = useState<{ id: number; name: string }>();
  const [deleting, setDeleting] = useState<AdminTag>();
  const [deciding, setDeciding] = useState<{ request: TagRequest; approve: boolean }>();
  const [note, setNote] = useState('');

  useEffect(() => {
    const ctl = new AbortController();
    Promise.all([
      apiFetch<AdminTag[]>('/api/tags?sort_by=name_asc', { signal: ctl.signal }),
      apiFetch<TagRequest[]>('/api/admin/tag-requests?status=Pending', { signal: ctl.signal }),
    ])
      .then(([t, p]) => {
        if (ctl.signal.aborted) return;
        setTags(t);
        setProposals(p);
        setProblem('');
      })
      .catch((err) => {
        if (ctl.signal.aborted) return;
        setProblem(failure(err, 'Could not load the tags.'));
      });
    return () => ctl.abort();
  }, [version]);

  // Runs one write, then reloads both lists so the screen matches the server.
  async function act(work: () => Promise<unknown>, done: string, fallback: string) {
    setBusy(true);
    setError('');
    setMessage('');
    try {
      await work();
      setMessage(done);
      setVersion((v) => v + 1);
      return true;
    } catch (err) {
      setError(failure(err, fallback));
      if (err instanceof ApiError && err.status === 409) setVersion((v) => v + 1);
      return false;
    } finally {
      setBusy(false);
    }
  }

  async function create(e: FormEvent) {
    e.preventDefault();
    if (!newName.trim()) {
      setError('Enter a tag name.');
      return;
    }
    const ok = await act(
      () => apiFetch('/api/admin/tags', { method: 'POST', json: { name: newName.trim() } }),
      'Tag created.',
      'Could not create the tag.',
    );
    if (ok) setNewName('');
  }

  async function rename(e: FormEvent) {
    e.preventDefault();
    if (!renaming) return;
    if (!renaming.name.trim()) {
      setError('Enter a tag name.');
      return;
    }
    const ok = await act(
      () =>
        apiFetch('/api/admin/tags/' + renaming.id, {
          method: 'PUT',
          json: { name: renaming.name.trim() },
        }),
      'Tag renamed.',
      'Could not rename the tag.',
    );
    if (ok) setRenaming(undefined);
  }

  async function remove() {
    if (!deleting) return;
    const ok = await act(
      () => apiFetch('/api/admin/tags/' + deleting.id, { method: 'DELETE' }),
      'Tag deleted.',
      'Could not delete the tag.',
    );
    if (ok) setDeleting(undefined);
  }

  async function decide(e: FormEvent) {
    e.preventDefault();
    if (!deciding) return;
    if (!note.trim()) {
      setError('Enter a note explaining the decision.');
      return;
    }
    const ok = await act(
      () =>
        apiFetch('/api/admin/tag-requests/' + deciding.request.id + '/decision', {
          method: 'POST',
          json: { approve: deciding.approve, decision_note: note.trim() },
        }),
      deciding.approve ? 'Proposal approved.' : 'Proposal rejected.',
      'Could not save the decision. Check the proposal before trying again.',
    );
    if (ok) setDeciding(undefined);
  }

  return (
    <main className="mx-auto max-w-5xl space-y-6 p-6">
      <h1 className="text-2xl font-semibold">Tags</h1>
      {message && (
        <p role="status" className="text-green-800">
          {message}
        </p>
      )}
      {(problem || error) && (
        <p role="alert" className="text-red-700">
          {problem || error}
        </p>
      )}

      <section aria-label="Approved tags" className="space-y-3">
        <h2 className="text-lg font-semibold">Approved tags</h2>
        <form onSubmit={(e) => void create(e)} className="flex gap-2" noValidate>
          <label htmlFor="new-tag" className="sr-only">
            New tag name
          </label>
          <input
            id="new-tag"
            value={newName}
            maxLength={64}
            onChange={(e) => setNewName(e.target.value)}
            className={control}
          />
          <button type="submit" className={control} disabled={busy}>
            Add tag
          </button>
        </form>
        {tags.length === 0 && !problem && <p>No tags yet.</p>}
        <ul className="space-y-2">
          {tags.map((tag) => (
            <li key={tag.id} className="flex flex-wrap items-center gap-3">
              {renaming?.id === tag.id ? (
                <form onSubmit={(e) => void rename(e)} className="flex gap-2" noValidate>
                  <label htmlFor="rename-tag" className="sr-only">
                    New name for {tag.name}
                  </label>
                  <input
                    id="rename-tag"
                    value={renaming.name}
                    maxLength={64}
                    onChange={(e) => setRenaming({ id: tag.id, name: e.target.value })}
                    className={control}
                  />
                  <button type="submit" className={control} disabled={busy}>
                    Save name
                  </button>
                  <button
                    type="button"
                    className={control}
                    disabled={busy}
                    onClick={() => setRenaming(undefined)}
                  >
                    Cancel
                  </button>
                </form>
              ) : (
                <>
                  <span>{tag.name}</span>
                  <button
                    type="button"
                    className="underline"
                    aria-label={'Rename ' + tag.name}
                    onClick={() => {
                      setError('');
                      setDeleting(undefined);
                      setRenaming({ id: tag.id, name: tag.name });
                    }}
                  >
                    Rename
                  </button>
                  <button
                    type="button"
                    className="underline"
                    aria-label={'Delete ' + tag.name}
                    onClick={() => {
                      setError('');
                      setRenaming(undefined);
                      setDeleting(tag);
                    }}
                  >
                    Delete
                  </button>
                </>
              )}
            </li>
          ))}
        </ul>
        {deleting && (
          <div
            role="group"
            aria-label={'Delete ' + deleting.name}
            className="space-y-2 rounded-lg border p-4"
          >
            <p>Delete the tag “{deleting.name}”? Events keep working without it.</p>
            <div className="flex gap-2">
              <button
                type="button"
                className={control}
                disabled={busy}
                onClick={() => void remove()}
              >
                Yes, delete tag
              </button>
              <button
                type="button"
                className={control}
                disabled={busy}
                onClick={() => setDeleting(undefined)}
              >
                Keep it
              </button>
            </div>
          </div>
        )}
      </section>

      <section aria-label="Tag proposals" className="space-y-3">
        <h2 className="text-lg font-semibold">Tag proposals</h2>
        {proposals.length === 0 && !problem && <p>No pending proposals.</p>}
        <ul className="space-y-2">
          {proposals.map((request) => (
            <li key={request.id} className="flex flex-wrap items-center gap-3">
              <span>{request.proposed_name}</span>
              <button
                type="button"
                className="underline"
                aria-label={'Approve ' + request.proposed_name}
                onClick={() => {
                  setError('');
                  setNote('');
                  setDeciding({ request, approve: true });
                }}
              >
                Approve
              </button>
              <button
                type="button"
                className="underline"
                aria-label={'Reject ' + request.proposed_name}
                onClick={() => {
                  setError('');
                  setNote('');
                  setDeciding({ request, approve: false });
                }}
              >
                Reject
              </button>
            </li>
          ))}
        </ul>
        {deciding && (
          <form
            onSubmit={(e) => void decide(e)}
            aria-label={
              (deciding.approve ? 'Approve ' : 'Reject ') + deciding.request.proposed_name
            }
            className="space-y-3 rounded-lg border p-4"
            noValidate
          >
            <h3 className="font-semibold">
              {deciding.approve ? 'Approve' : 'Reject'} “{deciding.request.proposed_name}”
            </h3>
            <label htmlFor="tag-decision-note" className="block text-sm font-medium">
              Note (required)
            </label>
            <textarea
              id="tag-decision-note"
              value={note}
              onChange={(e) => setNote(e.target.value)}
              className={control + ' w-full'}
            />
            <div className="flex gap-2">
              <button type="submit" className={control} disabled={busy}>
                Confirm {deciding.approve ? 'approval' : 'rejection'}
              </button>
              <button
                type="button"
                className={control}
                disabled={busy}
                onClick={() => setDeciding(undefined)}
              >
                Cancel
              </button>
            </div>
          </form>
        )}
      </section>
    </main>
  );
}
