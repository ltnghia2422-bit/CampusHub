import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { expect, test, vi, beforeEach } from 'vitest';
import { apiFetch, ApiError } from '../src/api/client';
vi.mock('../src/api/client', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../src/api/client')>()),
  apiFetch: vi.fn(),
}));
const api = vi.mocked(apiFetch);
beforeEach(() => {
  api.mockReset();
});
import { Registrants } from '../src/registrations/Registrants';
vi.mock('../src/auth/useAuth', () => ({
  useAuth: () => ({ user: { id: 1, canOrganize: true }, loading: false }),
}));
function show() {
  render(
    <MemoryRouter initialEntries={['/list/9']}>
      <Routes>
        <Route path="/list/:eventId" element={<Registrants />} />
      </Routes>
    </MemoryRouter>,
  );
}
test('searches, filters and displays totals outside the filtered list', async () => {
  const time = '2026-12-23T04:00:00Z';
  const data = {
    items: [
      {
        fullName: 'Student One',
        email: 'one@example.org',
        status: 'Registered',
        requestedAt: time,
        changedAt: time,
      },
    ],
    page: 1,
    total: 1,
    pageSize: 10,
    summary: {
      registered: 5,
      capacity: 9,
      pending: 1,
      cancelledByUser: 0,
      cancelledByOrganizer: 0,
      rejectedFull: 0,
    },
  };
  api.mockResolvedValueOnce(data).mockResolvedValueOnce({ ...data, total: 0, items: [] });
  show();
  expect(await screen.findByText('Student One')).toBeVisible();
  fireEvent.change(screen.getByLabelText('Search registrants'), { target: { value: 'A&B' } });
  fireEvent.change(screen.getByLabelText('Registration status'), {
    target: { value: 'RejectedFull' },
  });
  expect(await screen.findByText('No registrations match this view.')).toBeVisible();
  expect(screen.getByText('5 / 9 registered')).toBeVisible();
  expect(api).toHaveBeenLastCalledWith(
    '/api/registrations/events/9/registrants?page=1&q=A%26B&status=RejectedFull',
    expect.anything(),
  );
});
test('hides the roster when permission is denied', async () => {
  api.mockRejectedValueOnce(new ApiError(403, 'forbidden', 'Denied'));
  show();
  expect(await screen.findByRole('alert')).toHaveTextContent('access');
  expect(screen.queryAllByRole('article')).toHaveLength(0);
});
