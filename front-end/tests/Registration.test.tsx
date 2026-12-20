import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import { clearToken, setToken } from '../src/api/tokenStorage';
import { EventDetailPage } from '../src/events/EventDetailPage';
import type { EventDetail } from '../src/events/types';

const base: EventDetail = {
  id: 12,
  owner_id: 3,
  title: 'Career Fair',
  description: 'Meet employers.',
  location: 'Hall A',
  starts_at: '2030-01-10T09:00:00+07:00',
  ends_at: '2030-01-10T12:00:00+07:00',
  capacity: 10,
  registered_count: 4,
  remaining_seats: 6,
  cutoff_at: '2030-01-09T09:00:00+07:00',
  image_url: null,
  status: 'Published',
  version: 1,
  cancellation_reason: null,
  cancelled_at: null,
  created_at: '2029-12-01T09:00:00+07:00',
  tags: [],
  my_participation: null,
  is_following_organizer: false,
  allowed_actions: ['register'],
};

function reply(status: number, body: unknown) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function visit() {
  render(
    <MemoryRouter initialEntries={['/events/12']}>
      <Routes>
        <Route path="/events/:eventId" element={<EventDetailPage />} />
      </Routes>
    </MemoryRouter>,
  );
}

const outcome = {
  eventId: 12,
  cycleNo: 1,
  status: 'PendingConfirmation',
  requestedAt: '',
  changedAt: '',
  remainingSeats: 6,
};

beforeEach(() => setToken('tok'));
afterEach(() => {
  clearToken();
  vi.unstubAllGlobals();
});

test('registering sends the request and reloads the status', async () => {
  let details = base;
  const request = vi.fn().mockImplementation((_path: string, init?: RequestInit) => {
    if (init?.method === 'POST') {
      details = {
        ...base,
        my_participation: { status: 'PendingConfirmation', cycle_no: 1 },
        allowed_actions: ['withdraw_pending'],
      };
      return Promise.resolve(reply(200, outcome));
    }
    return Promise.resolve(reply(200, details));
  });
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Register' }));
  expect(await screen.findByText(/Pending. This request does not hold a seat/)).toBeInTheDocument();
  const post = request.mock.calls.find(([, init]) => init?.method === 'POST')!;
  expect(post[0]).toBe('/api/registrations/events/12');
  expect(post[1].body).toBeUndefined();
  expect(screen.getByRole('status')).toHaveTextContent('Your request was sent.');
  expect(screen.getByRole('button', { name: 'Withdraw request' })).toBeInTheDocument();
});

test('withdrawing a pending request needs a confirmation and sends the cycle', async () => {
  const pending: EventDetail = {
    ...base,
    my_participation: { status: 'PendingConfirmation', cycle_no: 2 },
    allowed_actions: ['withdraw_pending'],
  };
  const request = vi
    .fn()
    .mockImplementation((_path: string, init?: RequestInit) =>
      Promise.resolve(init?.method === 'POST' ? reply(200, outcome) : reply(200, pending)),
    );
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Withdraw request' }));
  expect(request.mock.calls.some(([, init]) => init?.method === 'POST')).toBe(false);
  fireEvent.click(screen.getByRole('button', { name: 'Yes, withdraw request' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Your request was withdrawn.');
  const post = request.mock.calls.find(([, init]) => init?.method === 'POST')!;
  expect(post[0]).toBe('/api/registrations/events/12/cancel');
  expect(JSON.parse(post[1].body)).toEqual({ expectedCycle: 2 });
});

test('cancelling a confirmed registration asks first', async () => {
  const registered: EventDetail = {
    ...base,
    my_participation: { status: 'Registered', cycle_no: 1 },
    allowed_actions: ['cancel'],
  };
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(reply(200, registered)));
  visit();
  expect(await screen.findByText('You are registered.')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Cancel registration' }));
  expect(screen.getByText(/Your seat may go to someone else/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Keep it' }));
  expect(screen.getByRole('button', { name: 'Cancel registration' })).toBeInTheDocument();
});

test('a conflict from the API is shown and the status is reloaded', async () => {
  const request = vi
    .fn()
    .mockImplementation((_path: string, init?: RequestInit) =>
      Promise.resolve(
        init?.method === 'POST'
          ? reply(409, { error: { code: 'event_full', message: 'The event is full.' } })
          : reply(200, base),
      ),
    );
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Register' }));
  expect(await screen.findByRole('alert')).toHaveTextContent(
    'The event is full. The status below was refreshed.',
  );
  const gets = request.mock.calls.filter(([, init]) => init?.method !== 'POST');
  expect(gets.length).toBeGreaterThanOrEqual(2);
});

test('a guest is asked to sign in', async () => {
  clearToken();
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(reply(200, { ...base, allowed_actions: [] })));
  visit();
  const link = await screen.findByRole('link', { name: 'Sign in' });
  expect(link).toHaveAttribute('href', '/login?returnTo=%2Fevents%2F12');
});
