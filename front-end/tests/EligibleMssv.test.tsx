import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';

import { AccountEditor } from '../src/admin/AccountEditor';

const account = {
  id: 4,
  email: 'an@example.vn',
  fullName: 'An Nguyen',
  status: 'Active',
  mssv: null,
  isStudent: false,
  canOrganize: false,
  canAdminister: false,
};

function reply(status: number, body: unknown) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

afterEach(() => vi.unstubAllGlobals());

test('searches the eligible list and fills the MSSV field', async () => {
  const request = vi.fn().mockResolvedValue(
    reply(200, {
      items: [{ mssv: '24127111', schoolEmail: '24127111@student.edu.vn' }],
      page: 1,
      pageSize: 10,
      total: 1,
    }),
  );
  vi.stubGlobal('fetch', request);
  render(<AccountEditor account={account} onSaved={() => {}} onCancel={() => {}} />);
  fireEvent.change(screen.getByLabelText('Search eligible MSSV'), { target: { value: '2412' } });
  fireEvent.click(screen.getByRole('button', { name: 'Find eligible MSSV' }));
  fireEvent.click(await screen.findByRole('button', { name: 'Use 24127111' }));
  expect(request.mock.calls[0][0]).toBe('/api/auth/eligible-students?q=2412&page=1');
  expect(screen.getByLabelText(/MSSV \(leave empty/)).toHaveValue('24127111');
});

test('says so when no eligible MSSV is left', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(reply(200, { items: [], page: 1, pageSize: 10, total: 0 })),
  );
  render(<AccountEditor account={account} onSaved={() => {}} onCancel={() => {}} />);
  fireEvent.click(screen.getByRole('button', { name: 'Find eligible MSSV' }));
  expect(await screen.findByText('No unassigned eligible MSSV found.')).toBeInTheDocument();
});

test('shows an error when the list cannot be loaded', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(reply(500, { error: { code: 'x', message: 'x' } })),
  );
  render(<AccountEditor account={account} onSaved={() => {}} onCancel={() => {}} />);
  fireEvent.click(screen.getByRole('button', { name: 'Find eligible MSSV' }));
  expect(await screen.findByRole('alert')).toHaveTextContent(
    'Could not load the eligible MSSV list.',
  );
});
