import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';

type Person = {
  userId: number;
  fullName: string;
  mssv: string | null;
  cycleNo: number;
  status: string;
  attendedAt: string | null;
};
type Roster = {
  items: Person[];
  title: string;
  total: number;
  registered: number;
  attendedCount: number;
  attendanceRate: number | null;
  pageSize: number;
};
const control = 'rounded-lg border border-slate-300 px-3 py-2 disabled:opacity-50';
const states: Record<string, string> = {
  Registered: 'Đã xác nhận',
  PendingConfirmation: 'Đang chờ',
  CancelledByOrganizer: 'Đã hủy',
  CancelledByUser: 'Đã hủy',
  RejectedFull: 'Hết chỗ',
};

export function Attendance() {
  const { eventId } = useParams();
  return <Register key={eventId} id={eventId ?? ''} />;
}
function Register({ id }: { id: string }) {
  const [page, setPage] = useState(1);
  const [filter, setFilter] = useState('');
  const [query, setQuery] = useState('');
  const [data, setData] = useState<Roster>();
  const [busy, setBusy] = useState(false);
  const [version, setVersion] = useState(0);
  const [problem, setProblem] = useState('');
  const [message, setMessage] = useState('');
  const base = '/api/events/' + encodeURIComponent(id);
  useEffect(() => {
    const ctl = new AbortController();
    setProblem('');
    setData(undefined);
    const params = new URLSearchParams({ page: String(page), q: query });
    if (filter) params.set('attended', filter);
    fetch(base + '/attendance?' + params, { signal: ctl.signal, credentials: 'same-origin' })
      .then(async (r) => {
        if (!r.ok)
          throw new Error(
            r.status === 403 ? 'Chỉ chủ sự kiện được xem danh sách.' : 'Không thể tải danh sách.',
          );
        const result: Roster = await r.json();
        if (ctl.signal.aborted) return;
        if (page > 1 && !result.items.length) setPage(page - 1);
        else setData(result);
      })
      .catch((err) => {
        if (!ctl.signal.aborted) setProblem(err instanceof Error ? err.message : 'Lỗi kết nối.');
      });
    return () => ctl.abort();
  }, [base, filter, page, query, version]);
  async function toggle(p: Person) {
    setBusy(true);
    setMessage('');
    try {
      const r = await fetch(base + '/participants/' + p.userId + '/attendance', {
        method: 'PATCH',
        credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ attended: !p.attendedAt, expectedCycle: p.cycleNo }),
      });
      setMessage(
        r.ok
          ? 'Đã cập nhật điểm danh.'
          : r.status === 409
            ? 'Đăng ký đã thay đổi. Hãy kiểm tra lại danh sách.'
            : 'Không thể lưu điểm danh.',
      );
    } catch {
      setMessage('Mất kết nối. Kiểm tra lại danh sách trước khi thử tiếp.');
    } finally {
      setBusy(false);
      setData(undefined);
      setVersion((n) => n + 1);
    }
  }
  return (
    <main className="mx-auto max-w-5xl space-y-5 p-5 text-slate-900">
      <p className="text-sm font-semibold text-teal-800">CampusHub / Điểm danh</p>
      <h1 className="text-3xl font-bold">{data?.title ?? 'Danh sách người tham gia'}</h1>
      {data && (
        <div className="rounded-2xl bg-teal-950 p-5 text-white">
          <div className="text-xl font-semibold">
            {data.attendedCount} / {data.registered} người đã đến
          </div>
          <p className="text-teal-100">
            {data.attendanceRate == null
              ? 'Chưa có dữ liệu điểm danh'
              : 'Tỷ lệ tham dự ' + data.attendanceRate + '%'}
          </p>
        </div>
      )}
      <form
        className="flex flex-wrap gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          setQuery(String(new FormData(e.currentTarget).get('q') ?? '').trim());
          setPage(1);
        }}
      >
        <input
          className={control}
          name="q"
          aria-label="Họ tên hoặc MSSV"
          placeholder="Họ tên hoặc MSSV"
          maxLength={200}
          disabled={busy}
        />
        <button className={control} disabled={busy}>
          Tìm
        </button>
        <select
          aria-label="Lọc điểm danh"
          className={control}
          value={filter}
          disabled={busy}
          onChange={(e) => {
            setFilter(e.target.value);
            setPage(1);
          }}
        >
          <option value="">Tất cả đăng ký</option>
          <option value="true">Đã tham dự</option>
          <option value="false">Chưa tham dự</option>
        </select>
      </form>
      <p role="status">{message}</p>
      {problem ? (
        <div role="alert">
          {problem}{' '}
          <button className={control} onClick={() => setVersion((n) => n + 1)}>
            Thử lại
          </button>
        </div>
      ) : !data ? (
        <p>Đang tải…</p>
      ) : (
        <>
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead>
                <tr className="bg-slate-100">
                  <th className="p-3">Người tham gia</th>
                  <th>Đăng ký</th>
                  <th>Điểm danh</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((p) => (
                  <tr key={p.userId} className="border-b border-slate-200">
                    <td className="p-3">
                      {p.fullName}
                      <div className="text-sm text-slate-600">{p.mssv}</div>
                    </td>
                    <td>{states[p.status] ?? p.status}</td>
                    <td>
                      <input
                        type="checkbox"
                        className="size-5 accent-teal-700"
                        aria-label={'Điểm danh ' + p.fullName}
                        checked={!!p.attendedAt}
                        disabled={busy || p.status !== 'Registered'}
                        onChange={() => void toggle(p)}
                      />
                      {p.attendedAt && (
                        <time dateTime={p.attendedAt} className="ml-2 text-sm">
                          {new Date(p.attendedAt).toLocaleString('vi-VN', {
                            timeZone: 'Asia/Ho_Chi_Minh',
                          })}
                        </time>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {!data.items.length && <p>Không có người tham gia phù hợp.</p>}
          <div className="flex items-center gap-3">
            <button
              className={control}
              disabled={busy || page === 1}
              onClick={() => setPage(page - 1)}
            >
              Trang trước
            </button>
            <span>
              Trang {page} · {data.total} kết quả
            </span>
            <button
              className={control}
              disabled={busy || page * data.pageSize >= data.total}
              onClick={() => setPage(page + 1)}
            >
              Trang sau
            </button>
          </div>
        </>
      )}
    </main>
  );
}
