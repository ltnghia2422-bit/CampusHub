import { useEffect, useState } from 'react';
import { apiFetch, ApiError } from '../api/client';
import './worklist.css';
const fmt = new Intl.DateTimeFormat('en-GB', {
  dateStyle: 'medium',
  timeStyle: 'short',
  timeZone: 'Asia/Ho_Chi_Minh',
});
export function formatTime(time: string) {
  return fmt.format(new Date(time)) + ' UTC+7';
}
export function usePage<T>(path: string) {
  const [version, setVersion] = useState(0);
  const key = path + '#' + version;
  const [result, set] = useState<{ key: string; data?: T; error?: string }>();
  useEffect(() => {
    const c = new AbortController();
    apiFetch<T>(path, { signal: c.signal })
      .then((data) => {
        if (!c.signal.aborted) set({ key, data });
      })
      .catch((e) => {
        if (!c.signal.aborted)
          set({
            key,
            error:
              e instanceof ApiError && e.status === 403
                ? 'You do not have access to this page.'
                : e instanceof ApiError && e.status === 404
                  ? 'This item is no longer available.'
                  : 'Could not load this page. Please refresh.',
          });
      });
    return () => c.abort();
  }, [path, key]);
  return {
    data: result?.key === key ? result.data : undefined,
    error: result?.key === key ? result.error : undefined,
    reload: () => setVersion((v) => v + 1),
  };
}
export function Pager({
  data,
  change,
}: {
  data: { page: number; pageSize: number; total: number };
  change: (page: number) => void;
}) {
  const pages = Math.ceil(data.total / data.pageSize);
  if (pages <= 1 && data.page === 1) return null;
  return (
    <nav className="work-top" aria-label="Results">
      <button disabled={data.page <= 1} onClick={() => change(data.page - 1)}>
        Previous
      </button>
      Page {data.page} of {Math.max(pages, data.page)}
      <button disabled={data.page >= pages} onClick={() => change(data.page + 1)}>
        Next
      </button>
    </nav>
  );
}
