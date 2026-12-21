import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { test, expect, vi } from 'vitest';
import { apiFetch } from '../src/api/client';
import { MyRegistrations } from '../src/registrations/MyRegistrations';
vi.mock('../src/api/client', () => ({ apiFetch: vi.fn(), ApiError: class extends Error {} }));
vi.mock('../src/api/tokenStorage', () => ({ getToken: () => 'test' }));
const account = vi.hoisted(() => ({ id: 4, mssv: '12345' as string | null }));
vi.mock('../src/auth/useAuth', () => ({ useAuth: () => ({ user: account, loading: false }) }));
const api = vi.mocked(apiFetch);
const date = '2026-12-29T02:00:00Z';
const item = {
  eventId: 5,
  title: 'Lab',
  location: 'A',
  cycleNo: 3,
  status: 'Registered',
  startsAt: date,
  endsAt: date,
  history: [{ changeNo: 1, cycleNo: 1, toStatus: 'Registered', occurredAt: date }],
};
function show(mssv: string | null = '12345') {
  account.mssv = mssv;
  render(
    <MemoryRouter>
      <MyRegistrations />
    </MemoryRouter>,
  );
}
test('blocks users without MSSV before requesting history', () => {
  api.mockClear();
  show(null);
  expect(screen.getByText(/assigned student ID/)).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Browse events' })).toHaveAttribute('href', '/events');
  expect(api).not.toHaveBeenCalled();
});
test('shows cancellation reason, history and pagination', async () => {
  api
    .mockResolvedValueOnce({
      items: [
        { ...item, status: 'CancelledByOrganizer', cancellationReason: 'Rain', cancelledAt: date },
      ],
      pageSize: 10,
      total: 11,
    })
    .mockResolvedValueOnce({ items: [], pageSize: 10, total: 11 });
  show();
  expect(await screen.findByText(/Rain/)).toBeInTheDocument();
  fireEvent.click(screen.getByText('Registration history'));
  expect(screen.getByText(/Cycle 1/)).toBeVisible();
  fireEvent.click(screen.getByText('Next'));
  expect(await screen.findByRole('link', { name: 'Browse events' })).toHaveAttribute(
    'href',
    '/events',
  );
  expect(api).toHaveBeenLastCalledWith('/api/registrations/me?page=2', expect.anything());
});
test.each([
  ['Registered', 'cancel', 'Cancel registration', 'Yes, cancel registration'],
  ['PendingConfirmation', 'withdraw_pending', 'Withdraw request', 'Yes, withdraw request'],
])('confirms %s changes with the displayed cycle', async (status, action, label, yes) => {
  api
    .mockReset()
    .mockResolvedValueOnce({ items: [{ ...item, status }] })
    .mockResolvedValueOnce({
      id: 5,
      my_participation: { status, cycle_no: 3 },
      allowed_actions: [action],
    })
    .mockResolvedValueOnce({ status: 'CancelledByUser' });
  show();
  fireEvent.click(await screen.findByText('Manage registration'));
  fireEvent.click(await screen.findByText(label));
  expect(api).toHaveBeenCalledTimes(2);
  fireEvent.click(screen.getByText(yes));
  expect(api).toHaveBeenLastCalledWith('/api/registrations/events/5/cancel', {
    method: 'POST',
    json: { expectedCycle: 3 },
  });
});
test('refuses stale cycles and offers a reload', async () => {
  api
    .mockReset()
    .mockResolvedValueOnce({ items: [item] })
    .mockResolvedValueOnce({
      id: 5,
      my_participation: { status: 'Registered', cycle_no: 4 },
      allowed_actions: ['cancel'],
    });
  show();
  fireEvent.click(await screen.findByText('Manage registration'));
  expect(await screen.findByText(/registration changed/)).toBeVisible();
  expect(screen.queryByText('Cancel registration')).toBeNull();
});
