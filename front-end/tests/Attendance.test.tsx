import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, test, vi, afterEach } from 'vitest';
import { App } from '../src/App';
afterEach(() => {
  vi.unstubAllGlobals();
});
const row = { userId: 4, fullName: 'Mai', status: 'Registered', cycleNo: 2, attendedAt: null };
const roster = {
  title: 'Fair',
  registered: 1,
  attendedCount: 0,
  attendanceRate: null,
  total: 2,
  pageSize: 10,
  items: [row, { ...row, userId: 5, fullName: 'Lan', status: 'PendingConfirmation' }],
};
function open() {
  render(
    <MemoryRouter initialEntries={['/organizer/events/7/attendance']}>
      <App />
    </MemoryRouter>,
  );
}
test('only confirmed participants can be checked in; reload after a stale cycle', async () => {
  const request = vi
    .fn()
    .mockImplementation(async (_: string, opts: RequestInit) =>
      opts.method === 'PATCH' ? new Response('', { status: 409 }) : Response.json(roster),
    );
  vi.stubGlobal('fetch', request);
  open();
  expect(await screen.findByLabelText('Check in Lan')).toBeDisabled();
  fireEvent.click(screen.getByLabelText('Check in Mai'));
  expect(await screen.findByText(/Registration changed/)).toBeInTheDocument();
  expect(request).toHaveBeenCalledWith(
    '/api/events/7/participants/4/attendance',
    expect.objectContaining({
      method: 'PATCH',
      body: JSON.stringify({ attended: true, expectedCycle: 2 }),
    }),
  );
  expect(await screen.findByLabelText('Check in Mai')).not.toBeChecked();
  fireEvent.change(screen.getByLabelText('Filter attendance'), { target: { value: 'false' } });
  await waitFor(() =>
    expect(request).toHaveBeenCalledWith(
      expect.stringContaining('attended=false'),
      expect.anything(),
    ),
  );
});
test('permission refusal hides the roster', async () => {
  vi.stubGlobal('fetch', async () => new Response('', { status: 403 }));
  open();
  expect(await screen.findByRole('alert')).toHaveTextContent('Only the event owner');
  expect(screen.queryByRole('checkbox')).not.toBeInTheDocument();
});

test('the participant list has a form to message the registered participants', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockImplementation(async () => Response.json(roster)),
  );
  open();
  expect(await screen.findByLabelText('Check in Mai')).toBeInTheDocument();
  expect(
    screen.getByRole('region', { name: 'Message the registered participants' }),
  ).toBeInTheDocument();
});
