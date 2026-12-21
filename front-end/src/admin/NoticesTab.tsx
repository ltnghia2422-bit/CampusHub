import { NoticeForm } from '../notifications/NoticeForm';

// SCR-14: Admin system-wide notice (UC-16).
export function NoticesTab() {
  return (
    <main className="mx-auto max-w-3xl space-y-4 p-6">
      <h1 className="text-2xl font-semibold">System notices</h1>
      <NoticeForm
        endpoint="/api/notifications/broadcast"
        heading="Send a system notice"
        audience="all active accounts"
      />
    </main>
  );
}
