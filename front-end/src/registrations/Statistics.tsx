import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';

type Totals = {
  title?: string;
  events?: Record<string, number>;
  capacity: number;
  registered: number;
  pending: number;
  cancelled: number;
  rejectedFull: number;
  remaining: number;
  totalRegistrations?: number;
  attendedCount?: number | null;
  attendanceRate?: number | null;
};
const labels: Record<string, string> = {
  Published: 'Đã đăng',
  Draft: 'Bản nháp',
  PendingApproval: 'Chờ duyệt',
  Cancelled: 'Đã hủy',
  Rejected: 'Từ chối',
};
export function EventStatsCards({ data }: { data: Totals }) {
  const series = [
    ['Đã xác nhận', data.registered, 'bg-teal-700'],
    ['Chờ xác nhận', data.pending, 'bg-amber-500'],
    ['Đã hủy', data.cancelled, 'bg-slate-400'],
    ['Hết chỗ', data.rejectedFull, 'bg-rose-400'],
  ] as const;
  const total = series.reduce((sum, [, n]) => sum + n, 0);
  return (
    <section className="mx-auto max-w-4xl p-6 text-slate-900">
      <p className="mb-2 text-sm font-semibold text-teal-800">CampusHub / Thống kê</p>
      <h1 className="text-3xl font-bold">{data.title ?? 'Sự kiện của tôi'}</h1>
      {data.events && (
        <div className="my-5 flex flex-wrap gap-4">
          {Object.entries(data.events).map(([key, count]) => (
            <span key={key}>
              {labels[key] ?? key} <b>{count}</b>
            </span>
          ))}
        </div>
      )}
      <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
        {series.map(([name, value, color]) => (
          <div key={name} className="rounded-xl border border-slate-200 p-4">
            <span className={'inline-block size-2 rounded-full ' + color} /> {name}
            <p className="mt-3 text-3xl font-bold">{value}</p>
          </div>
        ))}
      </div>
      <h2 className="mt-8 font-semibold">Phân bổ {total} lượt đăng ký</h2>
      {total ? (
        <div className="my-3 flex h-4 overflow-hidden rounded-full" aria-hidden="true">
          {series.map(([key, n, color]) => (
            <div key={key} className={color} style={{ width: (100 * n) / total + '%' }} />
          ))}
        </div>
      ) : (
        <p>Chưa có lượt đăng ký</p>
      )}
      <p className="mt-4">
        Đã xác nhận {data.registered} / {data.capacity} chỗ · Còn {data.remaining} chỗ
      </p>
      <p className="mt-2 text-slate-600">
        {data.attendanceRate == null
          ? 'Chưa có dữ liệu điểm danh'
          : 'Đã đến ' + data.attendedCount + ' người · Tỷ lệ tham dự ' + data.attendanceRate + '%'}
      </p>
    </section>
  );
}

export function Statistics() {
  const { eventId } = useParams();
  const [data, setData] = useState<Totals>();
  const [error, setError] = useState('');
  useEffect(() => {
    const controller = new AbortController();
    setData(undefined);
    setError('');
    const url = eventId
      ? '/api/events/' + encodeURIComponent(eventId) + '/stats'
      : '/api/organizers/me/stats';
    fetch(url, { signal: controller.signal, credentials: 'same-origin' })
      .then(async (r) => {
        if (!r.ok)
          throw new Error(
            r.status === 403 ? 'Bạn không có quyền xem thống kê.' : 'Chưa thể tải thống kê.',
          );
        const result = await r.json();
        if (!controller.signal.aborted) setData(result);
      })
      .catch((e) => {
        if (!controller.signal.aborted)
          setError(e instanceof Error ? e.message : 'Không thể kết nối.');
      });
    return () => controller.abort();
  }, [eventId]);
  if (error)
    return (
      <p role="alert" className="p-6">
        {error}
      </p>
    );
  return data ? (
    <EventStatsCards data={data} />
  ) : (
    <p role="status" className="p-6">
      Đang tải thống kê…
    </p>
  );
}
