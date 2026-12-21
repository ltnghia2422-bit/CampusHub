import { useEffect, useState, type FormEvent } from 'react';

import { ApiError, apiFetch } from '../api/client';
import type { Me } from '../auth/types';
import { AccountEditor } from './AccountEditor';
import type { Page } from './types';

const control = 'rounded-lg border border-slate-300 px-3 py-2';

function roles(account: Me): string {
  const names = [
    account.isStudent ? 'Student' : '',
    account.canOrganize ? 'Organizer' : '',
    account.canAdminister ? 'Admin' : '',
  ].filter(Boolean);
  return names.length > 0 ? names.join(', ') : 'User';
}

export function AccountsPage() {
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState('');
  const [query, setQuery] = useState('');
  const [text, setText] = useState('');
  const [data, setData] = useState<Page<Me>>();
  const [problem, setProblem] = useState('');
  const [editing, setEditing] = useState<Me>();
  const [saved, setSaved] = useState('');

  useEffect(() => {
    const ctl = new AbortController();
    const params = new URLSearchParams({ page: String(page), q: query });
    if (status) params.set('status', status);
    apiFetch<Page<Me>>('/api/auth/accounts?' + params, { signal: ctl.signal })
      .then((result) => {
        if (ctl.signal.aborted) return;
        setData(result);
        setProblem('');
      })
      .catch((err) => {
        if (ctl.signal.aborted) return;
        setProblem(
          err instanceof ApiError && err.status === 403
            ? 'Only administrators can view accounts.'
            : 'Could not load the accounts.',
        );
      });
    return () => ctl.abort();
  }, [page, query, status]);

  function search(e: FormEvent) {
    e.preventDefault();
    setPage(1);
    setQuery(text.trim());
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.pageSize)) : 1;

  return (
    <main className="mx-auto max-w-5xl space-y-4 p-6">
      <h1 className="text-2xl font-semibold">Accounts</h1>
      <form onSubmit={search} className="flex flex-wrap gap-2" role="search">
        <label className="sr-only" htmlFor="account-search">
          Search by name, email or MSSV
        </label>
        <input
          id="account-search"
          type="search"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Name, email or MSSV"
          className={control}
        />
        <label className="sr-only" htmlFor="account-status">
          Status
        </label>
        <select
          id="account-status"
          value={status}
          onChange={(e) => {
            setPage(1);
            setStatus(e.target.value);
          }}
          className={control}
        >
          <option value="">All statuses</option>
          <option value="Active">Active</option>
          <option value="Disabled">Disabled</option>
        </select>
        <button type="submit" className={control}>
          Search
        </button>
      </form>
      {saved && (
        <p role="status" className="text-green-800">
          {saved}
        </p>
      )}
      {editing && (
        <AccountEditor
          key={editing.id}
          account={editing}
          onCancel={() => setEditing(undefined)}
          onSaved={(updated) => {
            setData(
              (current) =>
                current && {
                  ...current,
                  items: current.items.map((item) => (item.id === updated.id ? updated : item)),
                },
            );
            setEditing(undefined);
            setSaved('Account updated.');
          }}
        />
      )}
      {problem && (
        <p role="alert" className="text-red-700">
          {problem}
        </p>
      )}
      {data && data.items.length === 0 && !problem && (
        <p className="empty-list">No accounts match.</p>
      )}
      {data && data.items.length > 0 && (
        <div className="table-frame" role="region" aria-label="Accounts table" tabIndex={0}>
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-300">
                <th className="py-2">Name</th>
                <th>Email</th>
                <th>MSSV</th>
                <th>Roles</th>
                <th>Status</th>
                <th>
                  <span className="sr-only">Actions</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((account) => (
                <tr key={account.id} className="border-b border-slate-200">
                  <td data-label="Name" className="py-2">
                    {account.fullName}
                  </td>
                  <td data-label="Email">{account.email}</td>
                  <td data-label="MSSV">{account.mssv ?? '-'}</td>
                  <td data-label="Roles">{roles(account)}</td>
                  <td data-label="Status">{account.status}</td>
                  <td data-label="Actions">
                    <button
                      type="button"
                      className="underline"
                      aria-label={'Edit ' + account.fullName}
                      onClick={() => {
                        setSaved('');
                        setEditing(account);
                      }}
                    >
                      Edit
                    </button>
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
