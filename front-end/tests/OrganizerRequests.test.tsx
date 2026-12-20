import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';

import { AdminPage } from '../src/admin/AdminPage';

const applicant = {
  id: 7,
  email: 'an@example.vn',
  fullName: 'An Nguyen',
  status: 'Active',
  mssv: '24127111',
  isStudent: true,
  canOrganize: false,
  canAdminister: false,
};

const pending = {
  id: 3,
  status: 'Pending',
  note: 'I run the AI club',
  submittedAt: '2026-12-01T09:00:00+07:00',
  decisionNote: null,
  decidedAt: null,
  applicant,
  decidedBy: null,
};

function reply(status: number, body: unknown) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

const list = (items: unknown[]) =>
  reply(200, { items, page: 1, pageSize: 10, total: items.length });

function visit() {
  render(
    <MemoryRouter>
      <AdminPage />
    </MemoryRouter>,
  );
  fireEvent.click(screen.getByRole('tab', { name: 'Organizer requests' }));
}

afterEach(() => vi.unstubAllGlobals());

test('lists pending requests first', async () => {
  const request = vi
    .fn()
    .mockImplementation((path: string) =>
      Promise.resolve(path.includes('organizer-requests') ? list([pending]) : list([])),
    );
  vi.stubGlobal('fetch', request);
  visit();
  expect(await screen.findByText('I run the AI club')).toBeInTheDocument();
  expect(screen.getByText('24127111')).toBeInTheDocument();
  expect(
    request.mock.calls.some(
      ([path]) => path === '/api/auth/organizer-requests?page=1&status=Pending',
    ),
  ).toBe(true);
});

test('approving needs a note and sends approve with it', async () => {
  const request = vi.fn().mockImplementation((path: string, init?: RequestInit) => {
    if (init?.method === 'POST')
      return Promise.resolve(reply(200, { ...pending, status: 'Approved' }));
    return Promise.resolve(path.includes('organizer-requests') ? list([pending]) : list([]));
  });
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Approve An Nguyen' }));
  fireEvent.click(screen.getByRole('button', { name: 'Confirm approval' }));
  expect(screen.getByRole('alert')).toHaveTextContent('Enter a note');
  fireEvent.change(screen.getByLabelText('Note (required)'), { target: { value: ' Verified ' } });
  fireEvent.click(screen.getByRole('button', { name: 'Confirm approval' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Request approved.');
  const post = request.mock.calls.find(([, init]) => init?.method === 'POST')!;
  expect(post[0]).toBe('/api/auth/organizer-requests/3/decision');
  expect(JSON.parse(post[1].body)).toEqual({ approve: true, note: 'Verified' });
});

test('a request decided by someone else shows the conflict', async () => {
  const request = vi.fn().mockImplementation((path: string, init?: RequestInit) => {
    if (init?.method === 'POST') {
      return Promise.resolve(
        reply(409, {
          error: { code: 'already_decided', message: 'This request has already been decided.' },
        }),
      );
    }
    return Promise.resolve(path.includes('organizer-requests') ? list([pending]) : list([]));
  });
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Reject An Nguyen' }));
  fireEvent.change(screen.getByLabelText('Note (required)'), { target: { value: 'Not eligible' } });
  fireEvent.click(screen.getByRole('button', { name: 'Confirm rejection' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('already been decided');
});

test('decided requests have no action buttons', async () => {
  vi.stubGlobal(
    'fetch',
    vi
      .fn()
      .mockImplementation((path: string) =>
        Promise.resolve(
          path.includes('organizer-requests')
            ? list([{ ...pending, status: 'Approved' }])
            : list([]),
        ),
      ),
  );
  visit();
  await screen.findByText('I run the AI club');
  expect(screen.queryByRole('button', { name: 'Approve An Nguyen' })).not.toBeInTheDocument();
});
