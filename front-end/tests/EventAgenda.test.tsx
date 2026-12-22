import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, test, vi } from 'vitest';
import { apiFetch } from '../src/api/client';
import { EventAgenda } from '../src/events/EventAgenda';

vi.mock('../src/api/client', () => ({ apiFetch: vi.fn() }));
const api = vi.mocked(apiFetch);
const event = {
  id: 23,
  title: 'Robotics lab',
  location: 'Hall A',
  starts_at: '2026-12-31T19:00:00Z',
  status: 'Published',
  registered_count: 5,
  capacity: 20,
};
function show(organizer = false) {
  render(
    <MemoryRouter>
      <EventAgenda organizer={organizer} />
    </MemoryRouter>,
  );
}

test('public agenda uses Vietnam time, links to the event and paginates', async () => {
  api
    .mockResolvedValueOnce({ items: [event], total_pages: 2 })
    .mockResolvedValueOnce({ items: [{ ...event, id: 24, title: 'Photo walk' }], total_pages: 2 });
  show();
  expect(await screen.findByRole('link', { name: 'Robotics lab' })).toHaveAttribute(
    'href',
    '/events/23',
  );
  expect(screen.getByText('02:00 · Hall A')).toBeInTheDocument();
  expect(screen.queryByText('Attendance')).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Next' }));
  expect(await screen.findByText('Photo walk')).toBeInTheDocument();
  expect(api).toHaveBeenLastCalledWith('/api/events?page=2', expect.anything());
  expect(screen.getByRole('button', { name: 'Next' })).toBeDisabled();
});
test('organizer sees event tools only on published rows', async () => {
  api.mockResolvedValueOnce({
    items: [event, { ...event, id: 45, title: 'Draft event', status: 'Draft' }],
  });
  show(true);
  expect(await screen.findByRole('link', { name: 'Attendance' })).toHaveAttribute(
    'href',
    '/organizer/events/23/attendance',
  );
  expect(screen.getByRole('link', { name: 'View stats' })).toHaveAttribute(
    'href',
    '/organizer/events/23/stats',
  );
  expect(screen.queryByRole('link', { name: 'Draft event' })).not.toBeInTheDocument();
  expect(api).toHaveBeenLastCalledWith('/api/organizer/events', expect.anything());
});
test('a failed agenda can be retried and an empty list is explicit', async () => {
  api
    .mockRejectedValueOnce(new Error('offline'))
    .mockResolvedValueOnce({ items: [], total_pages: 0 });
  show();
  fireEvent.click(await screen.findByRole('button', { name: 'Try again' }));
  expect(await screen.findByText('No events to show.')).toHaveAttribute('role', 'status');
  expect(screen.queryByRole('alert')).not.toBeInTheDocument();
});
