import { useEffect, useState, type FormEvent } from 'react';
import { useSearchParams } from 'react-router-dom';
import { apiFetch } from '../api/client';
import type { Tag } from './types';
import { EventAgenda } from './EventAgenda';
import './discovery.css';

function Tags({ ids, onChange }: { ids: number[]; onChange: (ids: number[]) => void }) {
  const [query, setQuery] = useState('');
  const [tags, setTags] = useState<Tag[]>([]);
  const [known, setKnown] = useState<Record<number, string>>({});
  const [error, setError] = useState(false);
  const [retry, setRetry] = useState(0);
  const keyword = query.trim().replace(/^#/, '');
  useEffect(() => {
    const c = new AbortController();
    const timer = setTimeout(
      () => {
        apiFetch<Tag[]>('/api/tags' + (keyword ? '?q=' + encodeURIComponent(keyword) : ''), {
          signal: c.signal,
        })
          .then((items) => {
            if (c.signal.aborted) return;
            setKnown((prev) => ({
              ...prev,
              ...Object.fromEntries(items.map((tag) => [tag.id, tag.name])),
            }));
            setTags(items);
            setError(false);
          })
          .catch(() => {
            if (!c.signal.aborted) setError(true);
          });
      },
      keyword ? 200 : 0,
    );
    return () => {
      clearTimeout(timer);
      c.abort();
    };
  }, [keyword, retry]);
  return (
    <fieldset>
      <legend>Tags · match all</legend>
      <input
        type="search"
        aria-label="Find a tag"
        placeholder="#Workshop"
        value={query}
        maxLength={64}
        onChange={(e) => setQuery(e.target.value)}
      />
      {error ? (
        <p role="alert">
          Tags unavailable.{' '}
          <button type="button" onClick={() => setRetry(retry + 1)}>
            Retry
          </button>
        </p>
      ) : tags.length === 0 && keyword ? (
        <p role="status">No matching tags.</p>
      ) : null}
      <div className="tag-options">
        {Array.from(new Set([...ids, ...tags.map((tag) => tag.id)])).map((id) => (
          <label key={id}>
            <input
              type="checkbox"
              checked={ids.includes(id)}
              onChange={(e) =>
                onChange(e.target.checked ? [...ids, id] : ids.filter((i) => i !== id))
              }
            />
            {known[id] ?? '#' + id}
          </label>
        ))}
      </div>
    </fieldset>
  );
}
function Filters({
  initial,
  apply,
}: {
  initial: URLSearchParams;
  apply: (params: URLSearchParams) => void;
}) {
  const [ids, setIds] = useState(() =>
    initial
      .getAll('tag_ids')
      .map(Number)
      .filter((id) => Number.isSafeInteger(id) && id > 0),
  );
  const [invalid, setInvalid] = useState(false);
  const [reset, setReset] = useState(0);
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    const start = String(data.get('start_date') || ''),
      end = String(data.get('end_date') || '');
    if (start && end && start > end) {
      setInvalid(true);
      return;
    }
    const next = new URLSearchParams();
    data.forEach((value, key) => {
      if (String(value).trim()) next.set(key, String(value).trim());
    });
    ids.forEach((id) => next.append('tag_ids', String(id)));
    setInvalid(false);
    apply(next);
  }
  return (
    <form key={reset} className="discovery-form" onSubmit={submit} role="search">
      <label>
        Search events
        <input
          type="search"
          name="q"
          placeholder="Keyword or #tag"
          maxLength={200}
          defaultValue={initial.get('q') ?? ''}
        />
      </label>
      <div className="date-pair">
        <label>
          Start date
          <input type="date" name="start_date" defaultValue={initial.get('start_date') ?? ''} />
        </label>
        <label>
          End date
          <input
            type="date"
            name="end_date"
            aria-invalid={invalid}
            onChange={() => setInvalid(false)}
            defaultValue={initial.get('end_date') ?? ''}
          />
        </label>
      </div>
      {invalid && <p role="alert">End date must be on or after start date.</p>}
      <label>
        Sort by
        <select name="sort_by" defaultValue={initial.get('sort_by') ?? 'starts_at_asc'}>
          <option value="starts_at_asc">Earliest first</option>
          <option value="starts_at_desc">Latest first</option>
          <option value="created_at_desc">Recently added</option>
          <option value="remaining_seats_desc">Most seats left</option>
        </select>
      </label>
      <label className="available">
        <input
          type="checkbox"
          name="available"
          value="true"
          defaultChecked={initial.get('available') === 'true'}
        />
        Only events with seats left
      </label>
      <Tags ids={ids} onChange={setIds} />
      <div className="filter-actions">
        <button type="submit" className="primary">
          Search
        </button>
        <button
          type="button"
          onClick={() => {
            setReset(reset + 1);
            setInvalid(false);
            setIds([]);
            apply(new URLSearchParams());
          }}
        >
          Clear filters
        </button>
      </div>
    </form>
  );
}

export function Discovery() {
  const [params, setParams] = useSearchParams();
  const query = new URLSearchParams();
  for (const key of ['q', 'start_date', 'end_date', 'sort_by', 'available', 'tag_ids'])
    for (const value of params.getAll(key)) query.append(key, value);
  const page = Number(params.get('page'));
  return (
    <main className="discovery">
      <h1>Discover events</h1>
      <div className="discovery-body">
        <Filters key={'form-' + query.toString()} initial={query} apply={setParams} />
        <EventAgenda
          key={'results-' + params.toString()}
          organizer={false}
          filters={query.toString()}
          initialPage={Number.isSafeInteger(page) && page > 0 ? page : 1}
          onPage={(next) => {
            const updated = new URLSearchParams(query);
            updated.set('page', String(next));
            setParams(updated);
          }}
        />
      </div>
    </main>
  );
}
