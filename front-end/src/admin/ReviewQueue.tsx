import { Link, useSearchParams } from 'react-router-dom';
import { usePage, Pager, formatTime } from '../ui/Worklist';
import { reviewLabel } from './reviewLabel';

type Entry = {
  id: number;
  proposedTitle: string;
  ownerName: string;
  status: string;
  kind: string;
  submittedAt: string;
};
type Queue = { items: Entry[]; total: number; pageSize: number; page: number };
export function ReviewQueue() {
  const [params, set] = useSearchParams();
  const status = params.get('status') ?? '';
  const page = Number(params.get('page')) || 1;
  const query = new URLSearchParams({ page: String(page) });
  if (status) query.set('status', status);
  const { data, error, reload } = usePage<Queue>('/api/admin/reviews?' + query);
  return (
    <main className="worklist">
      <div className="work-top">
        <h1>Approval queue</h1>
        <button onClick={reload}>Refresh</button>
      </div>
      <div className="work-top">
        <label>
          Review status
          <select
            value={status}
            onChange={(e) => set(e.target.value ? { status: e.target.value } : {})}
          >
            <option value="">Awaiting a decision</option>
            {['PendingReview', 'InReview', 'Approved', 'Rejected'].map((s) => (
              <option key={s} value={s}>
                {reviewLabel(s)}
              </option>
            ))}
          </select>
        </label>
        {data && (
          <p>
            {data.total} {data.total === 1 ? 'submission' : 'submissions'}
          </p>
        )}
      </div>
      {error ? (
        <p role="alert">{error}</p>
      ) : !data ? (
        <p role="status">Loading submissions…</p>
      ) : (
        <>
          {!data.items.length && <p role="status">No submissions in this view.</p>}
          {data.items.map((item) => (
            <article key={item.id} className="work-top">
              <div>
                <span className="work-badge">{reviewLabel(item.status)}</span>{' '}
                {reviewLabel(item.kind)}
                <h2>{item.proposedTitle}</h2>
                <p>
                  {item.ownerName} · {formatTime(item.submittedAt)}
                </p>
              </div>
              <Link
                className="work-primary"
                to={'/admin/reviews/' + item.id + '?' + query}
                aria-label={'Review ' + item.proposedTitle}
              >
                Review
              </Link>
            </article>
          ))}
          <Pager
            data={data}
            change={(next) => set({ ...Object.fromEntries(query), page: String(next) })}
          />
        </>
      )}
    </main>
  );
}
