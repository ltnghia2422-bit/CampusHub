import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { EmailPreferences } from '../src/notifications/EmailPreferences';

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe('EmailPreferences (F06-EXT, FR-44)', () => {
  it('loads the current preference and toggles it off via PUT', async () => {
    const fetchMock = vi
      .spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(jsonResponse({ emailNotificationsEnabled: true }))
      .mockResolvedValueOnce(jsonResponse({ emailNotificationsEnabled: false }));

    render(<EmailPreferences />);

    const toggle = await screen.findByRole('switch', { name: 'Receive email notifications' });
    expect(toggle).toHaveAttribute('aria-checked', 'true');

    fireEvent.click(toggle);

    await waitFor(() => expect(toggle).toHaveAttribute('aria-checked', 'false'));
    expect(screen.getByRole('status')).toHaveTextContent('Email notification copies disabled.');
    expect(fetchMock).toHaveBeenNthCalledWith(
      2,
      '/api/notifications/preferences',
      expect.objectContaining({
        method: 'PUT',
        body: JSON.stringify({ emailNotificationsEnabled: false }),
      }),
    );
  });

  it('keeps the previous state and shows an alert when updating fails', async () => {
    vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(jsonResponse({ emailNotificationsEnabled: false }))
      .mockResolvedValueOnce(
        jsonResponse({ error: { code: 'forbidden', message: 'Account is disabled.' } }, 403),
      );

    render(<EmailPreferences />);

    const toggle = await screen.findByRole('switch', { name: 'Receive email notifications' });
    expect(toggle).toHaveAttribute('aria-checked', 'false');

    fireEvent.click(toggle);

    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent('Account is disabled.');
    expect(toggle).toHaveAttribute('aria-checked', 'false');
  });

  it('shows an error alert when initial preference fetch fails', async () => {
    vi.spyOn(globalThis, 'fetch').mockRejectedValueOnce(new TypeError('offline'));

    render(<EmailPreferences />);

    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent('Connection lost.');
  });
});
