import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import { clearToken, setToken } from '../src/api/tokenStorage';
import { AuthProvider } from '../src/auth/AuthContext';
import { EventDetailPage } from '../src/events/EventDetailPage';
import type { EventDetail } from '../src/events/types';
import { RegistrationResultPage } from '../src/registrations/RegistrationResultPage';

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

const student = {
  id: 1,
  email: 'a@b.vn',
  fullName: 'An Nguyen',
  status: 'Active',
  mssv: '24127111',
  isStudent: true,
  canOrganize: false,
  canAdminister: false,
};

const outcome = (status: string) => ({
  eventId: 12,
  cycleNo: 1,
  status,
  requestedAt: '2030-01-05T09:00:00+07:00',
  changedAt: '2030-01-05T09:00:00+07:00',
  remainingSeats: 6,
});

function reply(status: number, body: unknown) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function visit(path = '/events/12', state?: unknown) {
  render(
    <MemoryRouter initialEntries={[{ pathname: path, state }]}>
      <AuthProvider>
        <Routes>
          <Route path="/events/:eventId" element={<EventDetailPage />} />
          <Route path="/events/:eventId/result" element={<RegistrationResultPage />} />
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  );
}

// Answers /me, the event, and POST/PUT calls from one place.
function server(details: EventDetail, write: (path: string, init: RequestInit) => Response) {
  return vi.fn().mockImplementation((path: string, init?: RequestInit) => {
    if (init?.method === 'POST' || init?.method === 'PUT')
      return Promise.resolve(write(path, init));
    return Promise.resolve(path.endsWith('/me') ? reply(200, student) : reply(200, details));
  });
}

const writes = (request: ReturnType<typeof vi.fn>) =>
  request.mock.calls.filter(([, init]) => init?.method === 'POST' || init?.method === 'PUT');

beforeEach(() => setToken('tok'));
afterEach(() => {
  clearToken();
  vi.unstubAllGlobals();
});

test('registering opens the result page with the outcome', async () => {
  const request = server(base, () => reply(200, outcome('PendingConfirmation')));
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Register' }));
  expect(await screen.findByRole('heading', { name: 'Registration result' })).toBeInTheDocument();
  expect(screen.getByRole('status')).toHaveTextContent(
    'Pending. This request does not hold a seat',
  );
  expect(screen.getByText(/does not reserve a seat/)).toBeInTheDocument();
  expect(screen.getByText('Seats left: 6')).toBeInTheDocument();
  const [post] = writes(request);
  expect(post[0]).toBe('/api/registrations/events/12');
  expect(post[1].body).toBeUndefined();
  expect(screen.getByRole('link', { name: 'Back to the event' })).toHaveAttribute(
    'href',
    '/events/12',
  );
});

test('a full event shows the rejection on the result page', async () => {
  vi.stubGlobal(
    'fetch',
    server(base, () => reply(200, outcome('RejectedFull'))),
  );
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Register' }));
  expect(await screen.findByRole('status')).toHaveTextContent(
    'rejected because the event was full',
  );
});

test('withdrawing a pending request needs a confirmation and sends the cycle', async () => {
  const pending: EventDetail = {
    ...base,
    my_participation: { status: 'PendingConfirmation', cycle_no: 2 },
    allowed_actions: ['withdraw_pending'],
  };
  const request = server(pending, () => reply(200, outcome('CancelledByUser')));
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Withdraw request' }));
  expect(writes(request)).toHaveLength(0);
  fireEvent.click(screen.getByRole('button', { name: 'Yes, withdraw request' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Your request was withdrawn.');
  const [post] = writes(request);
  expect(post[0]).toBe('/api/registrations/events/12/cancel');
  expect(JSON.parse(post[1].body)).toEqual({ expectedCycle: 2 });
});

test('cancelling a confirmed registration asks first', async () => {
  const registered: EventDetail = {
    ...base,
    my_participation: { status: 'Registered', cycle_no: 1 },
    allowed_actions: ['cancel'],
  };
  vi.stubGlobal(
    'fetch',
    server(registered, () => reply(200, outcome('CancelledByUser'))),
  );
  visit();
  expect(await screen.findByText('You are registered.')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Cancel registration' }));
  expect(screen.getByText(/Your seat may go to someone else/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Keep it' }));
  expect(screen.getByRole('button', { name: 'Cancel registration' })).toBeInTheDocument();
});

test('a lost response asks the user to check status without repeating the write', async () => {
  const write = vi.fn(() => {
    throw new TypeError('Offline');
  });
  vi.stubGlobal('fetch', server(base, write));
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Register' }));
  expect(await screen.findByRole('alert')).toHaveTextContent(
    'Connection lost. Check your registration status before trying again.',
  );
  expect(write).toHaveBeenCalledTimes(1);
});

test('a conflict from the API is shown and the status is reloaded', async () => {
  const request = server(base, () =>
    reply(409, { error: { code: 'event_full', message: 'The event is full.' } }),
  );
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Register' }));
  expect(await screen.findByRole('alert')).toHaveTextContent(
    'The event is full. Registration status was refreshed.',
  );
  const reads = request.mock.calls.filter(
    ([path, init]) => String(path).endsWith('/events/12') && !init?.method,
  );
  expect(reads.length).toBeGreaterThanOrEqual(2);
  expect(screen.queryByRole('heading', { name: 'Registration result' })).not.toBeInTheDocument();
});

test('the result page reads the status from the server when opened directly', async () => {
  const registered: EventDetail = {
    ...base,
    my_participation: { status: 'Registered', cycle_no: 1 },
    allowed_actions: ['cancel'],
  };
  vi.stubGlobal(
    'fetch',
    server(registered, () => reply(200, {})),
  );
  visit('/events/12/result');
  expect(await screen.findByText('You are registered.')).toBeInTheDocument();
  expect(screen.getByText('Seats left: 6')).toBeInTheDocument();
});

test('reloading a result ignores the stale outcome preserved in browser history', async () => {
  const current: EventDetail = {
    ...base,
    my_participation: { status: 'CancelledByUser', cycle_no: 1 },
    remaining_seats: 7,
    registered_count: 3,
  };
  const request = server(current, () => reply(500, {}));
  vi.stubGlobal('fetch', request);
  visit('/events/12/result', { action: 'register', outcome: outcome('Registered') });
  expect(screen.queryByText('You are registered.')).not.toBeInTheDocument();
  expect(await screen.findByRole('status')).toHaveTextContent('You cancelled your registration.');
  expect(screen.getByText('Seats left: 7')).toBeInTheDocument();
  expect(writes(request)).toHaveLength(0);
});

test('a guest is asked to sign in', async () => {
  clearToken();
  vi.stubGlobal(
    'fetch',
    server({ ...base, allowed_actions: [] }, () => reply(200, {})),
  );
  visit();
  const link = await screen.findByRole('link', { name: 'Sign in' });
  expect(link).toHaveAttribute('href', '/login?returnTo=%2Fevents%2F12');
});

test('a student can follow and unfollow the organizer', async () => {
  const request = server(base, (_path, init) =>
    reply(200, { organizerId: 3, following: JSON.parse(String(init.body)).following }),
  );
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Follow organizer' }));
  expect(await screen.findByRole('button', { name: 'Following organizer' })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  const put = writes(request).find(([, init]) => init?.method === 'PUT')!;
  expect(put[0]).toBe('/api/notifications/organizers/3/follow');
  expect(JSON.parse(put[1].body)).toEqual({ following: true });
  fireEvent.click(screen.getByRole('button', { name: 'Following organizer' }));
  expect(await screen.findByRole('button', { name: 'Follow organizer' })).toBeInTheDocument();
});

test('the follow button is hidden for people who are not students', async () => {
  vi.stubGlobal(
    'fetch',
    vi
      .fn()
      .mockImplementation((path: string) =>
        Promise.resolve(
          path.endsWith('/me')
            ? reply(200, { ...student, isStudent: false, mssv: null })
            : reply(200, base),
        ),
      ),
  );
  visit();
  await screen.findByRole('button', { name: 'Register' });
  expect(screen.queryByRole('button', { name: /organizer/i })).not.toBeInTheDocument();
});
