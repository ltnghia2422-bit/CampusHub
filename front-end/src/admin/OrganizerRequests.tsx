import { useEffect, useState, type FormEvent } from 'react';

import { ApiError, apiFetch } from '../api/client';
import type { OrganizerRequest, Page } from './types';

const control = 'rounded-lg border border-slate-300 px-3 py-2';
const dateTime = new Intl.DateTimeFormat('en-GB', { dateStyle: 'medium', timeStyle: 'short' });

type Decision = { request: OrganizerRequest; approve: boolean };

export function OrganizerRequests() {
  const [status, setStatus] = useState('Pending');
  const [page, setPage] = useState(1);
  const [version, setVersion] = useState(0);
  const [data, setData] = useState<Page<OrganizerRequest>>();
  const [problem, setProblem] = useState('');
  const [message, setMessage] = useState('');
  const [deciding, setDeciding] = useState<Decision>();
  const [note, setNote] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const ctl = new AbortController();
    const params = new URLSearchParams({ page: String(page) });
    if (status) params.set('status', status);
    apiFetch<Page<OrganizerRequest>>('/api/auth/organizer-requests?' + params, {
      signal: ctl.signal,
    })
      .then((result) => {
        if (ctl.signal.aborted) return;
        setData(result);
        setProblem('');
      })
      .catch((err) => {
        if (ctl.signal.aborted) return;
        setProblem(
          err instanceof ApiError && err.status === 403
            ? 'Only administrators can view requests.'
            : 'Could not load the requests.',
        );
      });
    return () => ctl.abort();
  }, [status, page, version]);

  function start(request: OrganizerRequest, approve: boolean) {
    setMessage('');
    setError('');
    setNote('');
    setDeciding({ request, approve });
  }

  async function decide(e: FormEvent) {
    e.preventDefault();
    if (!deciding) return;
    if (!note.trim()) {
      setError('Enter a note explaining the decision.');
      return;
    }
    setBusy(true);
    setError('');
    try {
      await apiFetch('/api/auth/organizer-requests/' + deciding.request.id + '/decision', {
        method: 'POST',
        json: { approve: deciding.approve, note: note.trim() },
      });
      setMessage(deciding.approve ? 'Request approved.' : 'Request rejected.');
      setDeciding(undefined);
      setVersion((v) => v + 1);
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        setError(err.message);
        setVersion((v) => v + 1);
      } else if (err instanceof ApiError && err.status === 403) {
        setError('Only administrators can decide requests.');
      } else if (err instanceof ApiError && err.status === 404) {
        setError('This request no longer exists.');
      } else {
        setError('Could not save the decision. Check the request before trying again.');
      }
    } finally {
      setBusy(false);
    }
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.pageSize)) : 1;

  return (
    <main className="mx-auto max-w-5xl space-y-4 p-6">
      <h1 className="text-2xl font-semibold">Organizer requests</h1>
      <div>
        <label htmlFor="request-status" className="sr-only">
          Request status
        </label>
        <select
          id="request-status"
          value={status}
          onChange={(e) => {
            setPage(1);
            setStatus(e.target.value);
          }}
          className={control}
        >
          <option value="Pending">Pending</option>
          <option value="Approved">Approved</option>
          <option value="Rejected">Rejected</option>
          <option value="">All</option>
        </select>
      </div>
      {message && (
        <p role="status" className="text-green-800">
          {message}
        </p>
      )}
      {problem && (
        <p role="alert" className="text-red-700">
          {problem}
        </p>
      )}
      {deciding && (
        <form
          onSubmit={(e) => void decide(e)}
          aria-label={
            (deciding.approve ? 'Approve ' : 'Reject ') + deciding.request.applicant.fullName
          }
          className="space-y-3 rounded-lg border p-4"
          noValidate
        >
          <h2 className="text-lg font-semibold">
            {deciding.approve ? 'Approve' : 'Reject'} {deciding.request.applicant.fullName}
          </h2>
          <label htmlFor="decision-note" className="block text-sm font-medium">
            Note (required)
          </label>
          <textarea
            id="decision-note"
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
          {error && (
            <p role="alert" className="text-sm text-red-700">
              {error}
            </p>
          )}
        </form>
      )}
      {!deciding && error && (
        <p role="alert" className="text-sm text-red-700">
          {error}
        </p>
      )}
      {data && data.items.length === 0 && !problem && <p className="empty-list">No requests.</p>}
      {data && data.items.length > 0 && (
        <div
          className="table-frame"
          role="region"
          aria-label="Organizer requests table"
          tabIndex={0}
        >
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-300">
                <th className="py-2">Applicant</th>
                <th>MSSV</th>
                <th>Submitted</th>
                <th>Note</th>
                <th>Status</th>
                <th>
                  <span className="sr-only">Actions</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((request) => (
                <tr key={request.id} className="border-b border-slate-200">
                  <td data-label="Applicant" className="py-2">
                    {request.applicant.fullName}
                    <br />
                    <span className="text-slate-600">{request.applicant.email}</span>
                  </td>
                  <td data-label="MSSV">{request.applicant.mssv ?? '-'}</td>
                  <td data-label="Submitted">{dateTime.format(new Date(request.submittedAt))}</td>
                  <td data-label="Note">{request.note ?? '-'}</td>
                  <td data-label="Status">{request.status}</td>
                  <td data-label="Actions" className="space-x-3">
                    {request.status === 'Pending' && (
                      <>
                        <button
                          type="button"
                          className="underline"
                          aria-label={'Approve ' + request.applicant.fullName}
                          onClick={() => start(request, true)}
                        >
                          Approve
                        </button>
                        <button
                          type="button"
                          className="underline"
                          aria-label={'Reject ' + request.applicant.fullName}
                          onClick={() => start(request, false)}
                        >
                          Reject
                        </button>
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {data && (
        <nav aria-label="Pagination" className="flex items-center gap-3 text-sm">
          <button
            type="button"
            className={control}
            disabled={page <= 1}
            onClick={() => setPage(page - 1)}
          >
            Previous
          </button>
          <span>
            Page {data.page} of {totalPages}
          </span>
          <button
            type="button"
            className={control}
            disabled={page >= totalPages}
            onClick={() => setPage(page + 1)}
          >
            Next
          </button>
        </nav>
      )}
    </main>
  );
}
