import { useEffect, useState } from 'react';

import { apiFetch, ApiError } from '../api/client';

type NotificationPreferences = {
  emailNotificationsEnabled: boolean;
};

const PREFERENCES_PATH = '/api/notifications/preferences';

export function EmailPreferences() {
  const [enabled, setEnabled] = useState<boolean | null>(null);
  const [saving, setSaving] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    apiFetch<NotificationPreferences>(PREFERENCES_PATH, { signal: controller.signal })
      .then((data) => {
        setEnabled(data.emailNotificationsEnabled);
        setError(null);
      })
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === 'AbortError') return;
        setError(
          err instanceof ApiError ? err.message : 'Unable to load notification preferences.',
        );
      });
    return () => controller.abort();
  }, []);

  async function handleToggle() {
    if (enabled === null || saving) return;
    const nextValue = !enabled;
    setSaving(true);
    setError(null);
    setStatusMessage(null);
    try {
      const updated = await apiFetch<NotificationPreferences>(PREFERENCES_PATH, {
        method: 'PUT',
        json: { emailNotificationsEnabled: nextValue },
      });
      setEnabled(updated.emailNotificationsEnabled);
      setStatusMessage(
        updated.emailNotificationsEnabled
          ? 'Email notification copies enabled.'
          : 'Email notification copies disabled.',
      );
    } catch (err: unknown) {
      setError(
        err instanceof ApiError ? err.message : 'Unable to update notification preferences.',
      );
    } finally {
      setSaving(false);
    }
  }

  return (
    <main className="mx-auto max-w-2xl p-6 text-slate-900">
      <p className="mb-2 text-sm font-semibold text-teal-800">CampusHub / Account Settings</p>
      <h1 className="text-2xl font-bold">Notification Preferences</h1>
      <p className="mt-2 text-sm text-slate-600">
        Choose whether CampusHub sends an asynchronous email copy for eligible in-app notifications
        (N1–N9). In-app notifications remain active regardless of this setting.
      </p>

      {error && (
        <div
          role="alert"
          className="mt-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800"
        >
          {error}
        </div>
      )}

      {statusMessage && (
        <div
          role="status"
          className="mt-4 rounded-lg border border-teal-200 bg-teal-50 px-4 py-3 text-sm text-teal-900"
        >
          {statusMessage}
        </div>
      )}

      <section className="mt-6 rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
        {enabled === null && !error ? (
          <p className="text-sm text-slate-500">Loading preferences...</p>
        ) : (
          <div className="flex items-center justify-between gap-4">
            <div>
              <h2 className="text-base font-semibold text-slate-900">
                Receive email notifications
              </h2>
              <p className="mt-1 text-sm text-slate-600">
                Send copies of registration updates, event notices, and system broadcasts to your
                account email.
              </p>
            </div>
            <button
              type="button"
              role="switch"
              aria-checked={Boolean(enabled)}
              aria-label="Receive email notifications"
              disabled={enabled === null || saving}
              onClick={() => void handleToggle()}
              className={`relative inline-flex h-6 w-11 shrink-0 cursor-pointer items-center rounded-full border-2 border-transparent transition-colors focus:ring-2 focus:ring-teal-700 focus:ring-offset-2 focus:outline-none disabled:cursor-not-allowed disabled:opacity-50 ${
                enabled ? 'bg-teal-700' : 'bg-slate-300'
              }`}
            >
              <span
                aria-hidden="true"
                className={`inline-block size-5 transform rounded-full bg-white shadow-sm transition-transform ${
                  enabled ? 'translate-x-5' : 'translate-x-0'
                }`}
              />
            </button>
          </div>
        )}
      </section>
    </main>
  );
}
