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
