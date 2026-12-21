import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, test, vi } from 'vitest';
import { OrganizerEvents } from '../src/events/OrganizerEvents';
import { apiFetch } from '../src/api/client';
vi.mock('../src/auth/useAuth', () => ({ useAuth: () => ({ user: { id: 1 } }) }));
vi.mock('../src/api/client', () => ({ apiFetch: vi.fn(), ApiError: class extends Error {} }));
const api = vi.mocked(apiFetch);
const item = {
  id: 5,
  title: 'Lab',
  version: 4,
  status: 'Draft',
  starts_at: '2026-12-29T12:00:00Z',
  can_manage: true,
};
function show(readOnly = false, status = 'Draft') {
  api.mockReset().mockResolvedValueOnce({ items: [{ ...item, status }], is_read_only: readOnly });
  render(
    <MemoryRouter>
      <OrganizerEvents />
    </MemoryRouter>,
  );
}
test('former organizer can inspect the list without controls', async () => {
  show(true);
  expect(await screen.findByText('Lab')).toBeVisible();
  expect(screen.queryByText('Delete draft')).toBeNull();
});
test('only sends the displayed version after confirmation', async () => {
  show();
  api.mockResolvedValueOnce({}).mockResolvedValueOnce({ items: [], is_read_only: false });
  fireEvent.click(await screen.findByText('Submit for review'));
  expect(api).toHaveBeenCalledTimes(1);
  fireEvent.click(screen.getByText('Confirm'));
  expect(await screen.findByText('Submitted for review.')).toBeVisible();
  expect(api).toHaveBeenCalledWith('/api/organizer/events/5/submit', {
    method: 'POST',
    json: { expected_version: 4 },
  });
});
test('cancellation requires a reason and can be abandoned', async () => {
  show(false, 'Published');
  fireEvent.click(await screen.findByText('Cancel event'));
  expect(screen.getByText('Confirm')).toBeDisabled();
  fireEvent.click(screen.getByText('Go back'));
  expect(api).toHaveBeenCalledTimes(1);
});
