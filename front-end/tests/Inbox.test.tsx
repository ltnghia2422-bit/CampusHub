import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { expect, test, vi } from 'vitest';
import { Inbox } from '../src/notifications/Inbox';
import { apiFetch } from '../src/api/client';
vi.mock('../src/auth/useAuth', () => ({ useAuth: () => ({ user: { id: 1 } }) }));
vi.mock('../src/api/client', () => ({ apiFetch: vi.fn() }));
const api = vi.mocked(apiFetch);
const item = {
  id: 3,
  eventId: 4,
  subject: 'Club day',
  body: 'Updated',
  isRead: false,
  createdAt: '2026-12-22T00:00:00Z',
};
function show() {
  render(
    <MemoryRouter>
      <Routes>
        <Route path="/" element={<Inbox />} />
        <Route path="/events/4" element={<p>Event detail</p>} />
      </Routes>
    </MemoryRouter>,
  );
}
test('opens the correct event after marking a personal message read', async () => {
  api.mockResolvedValueOnce({ items: [item], unreadCount: 1 }).mockResolvedValueOnce({});
  show();
  fireEvent.click(await screen.findByText('View event'));
  expect(await screen.findByText('Event detail')).toBeVisible();
  expect(api).toHaveBeenCalledWith('/api/notifications/3/read', { method: 'POST' });
});
test('refreshes unread count after mark all', async () => {
  api
    .mockResolvedValueOnce({ items: [item], unreadCount: 1 })
    .mockResolvedValueOnce({})
    .mockResolvedValueOnce({ items: [], unreadCount: 0 });
  show();
  fireEvent.click(await screen.findByText('Mark all as read'));
  expect(await screen.findByText('0 unread')).toBeVisible();
  expect(api).toHaveBeenCalledWith('/api/notifications/read-all', { method: 'POST' });
});
