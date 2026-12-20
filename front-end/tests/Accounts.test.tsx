import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';

import { AccountsPage } from '../src/admin/AccountsPage';

const account = (id: number, name: string, over: object = {}) => ({
  id,
  email: name.toLowerCase().replace(' ', '.') + '@example.vn',
  fullName: name,
  status: 'Active',
  mssv: null,
  isStudent: false,
  canOrganize: false,
  canAdminister: false,
  ...over,
});

function reply(status: number, body: unknown) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function visit() {
  render(
    <MemoryRouter>
      <AccountsPage />
    </MemoryRouter>,
  );
}

afterEach(() => vi.unstubAllGlobals());

test('lists accounts with MSSV, roles and status', async () => {
  const request = vi.fn().mockResolvedValue(
    reply(200, {
      items: [
        account(1, 'An Nguyen', { mssv: '24127111', isStudent: true, canOrganize: true }),
        account(2, 'Binh Tran', { status: 'Disabled' }),
      ],
      page: 1,
      pageSize: 10,
      total: 2,
    }),
  );
  vi.stubGlobal('fetch', request);
  visit();
  expect(await screen.findByText('An Nguyen')).toBeInTheDocument();
  expect(screen.getByText('24127111')).toBeInTheDocument();
  expect(screen.getByText('Student, Organizer')).toBeInTheDocument();
  expect(screen.getByRole('cell', { name: 'Disabled' })).toBeInTheDocument();
  expect(request.mock.calls[0][0]).toBe('/api/auth/accounts?page=1&q=');
});

test('search and status filter go to the API from page 1', async () => {
  const request = vi
    .fn()
    .mockImplementation(() =>
      Promise.resolve(
        reply(200, { items: [account(1, 'An Nguyen')], page: 1, pageSize: 10, total: 1 }),
      ),
    );
  vi.stubGlobal('fetch', request);
  visit();
  await screen.findByText('An Nguyen');
  fireEvent.change(screen.getByLabelText('Search by name, email or MSSV'), {
    target: { value: ' an ' },
  });
  fireEvent.change(screen.getByLabelText('Status'), { target: { value: 'Disabled' } });
  fireEvent.click(screen.getByRole('button', { name: 'Search' }));
  await screen.findByText('An Nguyen');
  const urls = request.mock.calls.map((call) => String(call[0]));
  expect(urls[urls.length - 1]).toBe('/api/auth/accounts?page=1&q=an&status=Disabled');
});

test('moves between pages of 10', async () => {
  const request = vi.fn().mockImplementation((path: string) => {
    const second = path.includes('page=2');
    return Promise.resolve(
      reply(200, {
        items: [account(second ? 11 : 1, second ? 'Cuong Le' : 'An Nguyen')],
        page: second ? 2 : 1,
        pageSize: 10,
        total: 11,
      }),
    );
  });
  vi.stubGlobal('fetch', request);
  visit();
  await screen.findByText('An Nguyen');
  expect(screen.getByText('Page 1 of 2')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Next' }));
  expect(await screen.findByText('Cuong Le')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Next' })).toBeDisabled();
});

test('a non-admin sees a permission message', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(reply(403, { error: { code: 'forbidden', message: 'No.' } })),
  );
  visit();
  expect(await screen.findByRole('alert')).toHaveTextContent('Only administrators');
});

const one = (over: object = {}) =>
  reply(200, {
    items: [account(5, 'An Nguyen', { mssv: '24127111', isStudent: true, ...over })],
    page: 1,
    pageSize: 10,
    total: 1,
  });

function type(label: string, value: string) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
}

test('editing sends only the changed fields with the note, after a confirmation', async () => {
  const request = vi
    .fn()
    .mockImplementation((_path: string, init?: RequestInit) =>
      Promise.resolve(
        init?.method === 'PATCH'
          ? reply(
              200,
              account(5, 'An Nguyen', { mssv: '24127111', isStudent: true, canOrganize: true }),
            )
          : one(),
      ),
    );
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Edit An Nguyen' }));
  fireEvent.click(screen.getByLabelText('Organizer'));
  type('Note (required)', ' Approved by committee ');
  fireEvent.click(screen.getByRole('button', { name: 'Review changes' }));
  expect(screen.getByText('Grant Organizer')).toBeInTheDocument();
  expect(request.mock.calls.some(([, init]) => init?.method === 'PATCH')).toBe(false);
  fireEvent.click(screen.getByRole('button', { name: 'Confirm' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Account updated.');
  const patch = request.mock.calls.find(([, init]) => init?.method === 'PATCH')!;
  expect(patch[0]).toBe('/api/auth/accounts/5');
  expect(JSON.parse(patch[1].body)).toEqual({ isOrganizer: true, note: 'Approved by committee' });
  expect(screen.getByText('Student, Organizer')).toBeInTheDocument();
});

test('clearing the MSSV revokes it with null', async () => {
  const request = vi
    .fn()
    .mockImplementation((_path: string, init?: RequestInit) =>
      Promise.resolve(init?.method === 'PATCH' ? reply(200, account(5, 'An Nguyen')) : one()),
    );
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Edit An Nguyen' }));
  type('MSSV (leave empty to revoke)', '');
  type('Note (required)', 'Left the school');
  fireEvent.click(screen.getByRole('button', { name: 'Review changes' }));
  expect(screen.getByText('Revoke MSSV')).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Confirm' }));
  await screen.findByRole('status');
  const patch = request.mock.calls.find(([, init]) => init?.method === 'PATCH')!;
  expect(JSON.parse(patch[1].body)).toEqual({ mssv: null, note: 'Left the school' });
});

test('a note and at least one change are required before confirming', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(one()));
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Edit An Nguyen' }));
  fireEvent.click(screen.getByRole('button', { name: 'Review changes' }));
  expect(screen.getByRole('alert')).toHaveTextContent('Change at least one field.');
  fireEvent.click(screen.getByLabelText('Admin'));
  fireEvent.click(screen.getByRole('button', { name: 'Review changes' }));
  expect(screen.getByRole('alert')).toHaveTextContent('Enter a note');
});

test('a conflict from the API is shown to the admin', async () => {
  const request = vi.fn().mockImplementation((_path: string, init?: RequestInit) =>
    Promise.resolve(
      init?.method === 'PATCH'
        ? reply(409, {
            error: {
              code: 'mssv_taken',
              message: 'This MSSV is already assigned to another account.',
            },
          })
        : one(),
    ),
  );
  vi.stubGlobal('fetch', request);
  visit();
  fireEvent.click(await screen.findByRole('button', { name: 'Edit An Nguyen' }));
  type('MSSV (leave empty to revoke)', '24999999');
  type('Note (required)', 'Fix MSSV');
  fireEvent.click(screen.getByRole('button', { name: 'Review changes' }));
  fireEvent.click(screen.getByRole('button', { name: 'Confirm' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('already assigned');
});
