import { useEffect, useState, type FormEvent } from 'react';
import { Link, useSearchParams } from 'react-router-dom';

import { apiFetch } from '../api/client';
import type { Tag } from './types';

type EventCard = {
  id: number;
  title: string;
  location: string;
  starts_at: string;
  remaining_seats: number;
  capacity: number;
  tags: Tag[];
};

type EventPage = {
  items: EventCard[];
  total: number;
  page: number;
  total_pages: number;
};

const SORTS: [string, string][] = [
  ['starts_at_asc', 'Soonest first'],
  ['starts_at_desc', 'Latest first'],
  ['created_at_desc', 'Newest added'],
  ['remaining_seats_desc', 'Most seats left'],
];

const dateTime = new Intl.DateTimeFormat('en-GB', { dateStyle: 'medium', timeStyle: 'short' });
const field = 'rounded-lg border border-slate-300 px-3 py-2';

export function DiscoveryPage() {
  const [params, setParams] = useSearchParams();
  const [tags, setTags] = useState<Tag[]>([]);
  const [data, setData] = useState<EventPage>();
  const [problem, setProblem] = useState('');
  const [text, setText] = useState(params.get('q') ?? '');
  const query = params.toString();
  const selected = params.getAll('tag_ids');

  useEffect(() => {
    apiFetch<Tag[]>('/api/tags')
      .then(setTags)
      .catch(() => setTags([]));
  }, []);

  useEffect(() => {
    const ctl = new AbortController();
    apiFetch<EventPage>('/api/events' + (query ? '?' + query : ''), { signal: ctl.signal })
      .then((page) => {
        if (ctl.signal.aborted) return;
        setProblem('');
        setData(page);
      })
      .catch((err) => {
        if (ctl.signal.aborted) return;
        setData(undefined);
        setProblem(
          err?.status === 422
            ? 'Please check the filters (for example, the end date must not be before the start date).'
            : 'Could not load events. Please try again.',
        );
      });
    return () => ctl.abort();
  }, [query]);

  // Any change to a filter goes back to page 1.
  function update(change: (next: URLSearchParams) => void) {
    const next = new URLSearchParams(params);
    change(next);
    next.delete('page');
    setParams(next);
  }

  function setOrDelete(next: URLSearchParams, key: string, value: string) {
    if (value) next.set(key, value);
    else next.delete(key);
  }

  function search(e: FormEvent) {
    e.preventDefault();
    update((next) => setOrDelete(next, 'q', text.trim()));
  }

  function toggleTag(id: string) {
    update((next) => {
      const rest = next.getAll('tag_ids').filter((t) => t !== id);
      next.delete('tag_ids');
      for (const t of selected.includes(id) ? rest : [...rest, id]) next.append('tag_ids', t);
    });
  }

  function goToPage(page: number) {
    const next = new URLSearchParams(params);
    next.set('page', String(page));
    setParams(next);
  }

  function clear() {
    setText('');
    setParams(new URLSearchParams());
  }

  const page = data?.page ?? 1;

  return (
    <main className="mx-auto max-w-4xl space-y-4 p-6">
      <h1 className="text-2xl font-semibold">Discover events</h1>
      <form onSubmit={search} className="flex gap-2" role="search">
        <input
          type="search"
          aria-label="Search events"
          className={field + ' flex-1'}
          maxLength={200}
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <button type="submit" className={field}>
          Search
        </button>
      </form>

      <section aria-label="Filters" className="space-y-2 rounded-lg border p-4">
        <div className="flex flex-wrap items-end gap-3">
          <label className="text-sm">
            From
            <input
              type="date"
              className={field + ' ml-2'}
              value={params.get('start_date') ?? ''}
              onChange={(e) => update((n) => setOrDelete(n, 'start_date', e.target.value))}
            />
          </label>
          <label className="text-sm">
            To
            <input
              type="date"
              className={field + ' ml-2'}
              value={params.get('end_date') ?? ''}
              onChange={(e) => update((n) => setOrDelete(n, 'end_date', e.target.value))}
            />
          </label>
          <label className="text-sm">
            <input
              type="checkbox"
              checked={params.get('available') === 'true'}
              onChange={(e) =>
                update((n) => setOrDelete(n, 'available', e.target.checked ? 'true' : ''))
              }
            />{' '}
            Only events with seats left
          </label>
          <label className="text-sm">
            Sort by
            <select
              className={field + ' ml-2'}
              value={params.get('sort_by') ?? 'starts_at_asc'}
              onChange={(e) =>
                update((n) =>
                  setOrDelete(
                    n,
                    'sort_by',
                    e.target.value === 'starts_at_asc' ? '' : e.target.value,
                  ),
                )
              }
            >
              {SORTS.map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </label>
        </div>
        {tags.length > 0 && (
          <fieldset className="flex flex-wrap gap-3">
            <legend className="text-sm font-medium">Tags</legend>
            {tags.map((tag) => (
              <label key={tag.id} className="text-sm">
                <input
                  type="checkbox"
                  checked={selected.includes(String(tag.id))}
                  onChange={() => toggleTag(String(tag.id))}
                />{' '}
                {tag.name}
              </label>
            ))}
          </fieldset>
        )}
        <button type="button" className={field} onClick={clear}>
          Clear filters
        </button>
      </section>

      {problem && (
        <p role="alert" className="text-red-700">
          {problem}
        </p>
      )}
      {!problem && !data && <p>Loading…</p>}
      {data && data.items.length === 0 && (
        <p>No events match your search. Try clearing some filters.</p>
      )}
      {data && data.items.length > 0 && (
        <>
          <p className="text-sm">{data.total} events found</p>
          <ul className="space-y-3">
            {data.items.map((ev) => (
              <li key={ev.id} className="rounded-lg border p-4">
                <Link to={'/events/' + ev.id} className="text-lg font-medium underline">
                  {ev.title}
                </Link>
                <p className="text-sm">
                  {dateTime.format(new Date(ev.starts_at))} · {ev.location}
                </p>
                <p className="text-sm">
                  {ev.remaining_seats === 0
                    ? 'Full'
                    : ev.remaining_seats + ' of ' + ev.capacity + ' seats left'}
                </p>
                {ev.tags.length > 0 && (
                  <p className="text-sm">{ev.tags.map((t) => t.name).join(', ')}</p>
                )}
              </li>
            ))}
          </ul>
          {data.total_pages > 1 && (
            <nav aria-label="Pagination" className="flex items-center gap-3">
              <button
                type="button"
                className={field}
                disabled={page <= 1}
                onClick={() => goToPage(page - 1)}
              >
                Previous
              </button>
              <span className="text-sm">
                Page {page} of {data.total_pages}
              </span>
              <button
                type="button"
                className={field}
                disabled={page >= data.total_pages}
                onClick={() => goToPage(page + 1)}
              >
                Next
              </button>
            </nav>
          )}
        </>
      )}
    </main>
  );
}
