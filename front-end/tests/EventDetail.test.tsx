import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';

import { EventDetailPage } from '../src/events/EventDetailPage';
import type { EventDetail } from '../src/events/types';

const event: EventDetail = {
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
  tags: [{ id: 1, name: 'Career' }],
  my_participation: null,
  is_following_organizer: false,
  allowed_actions: [],
};

function visit(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/events/:eventId" element={<EventDetailPage />} />
        <Route path="/" element={<p>Events</p>} />
      </Routes>
    </MemoryRouter>,
  );
}

function reply(status: number, body: unknown) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

afterEach(() => {
  vi.unstubAllGlobals();
  window.localStorage.clear();
});

test('shows the event details', async () => {
  const request = vi.fn().mockResolvedValue(reply(200, event));
  vi.stubGlobal('fetch', request);
  visit('/events/12');
  expect(await screen.findByRole('heading', { name: 'Career Fair' })).toBeInTheDocument();
  expect(screen.getByRole('link', { name: /Back to events/ })).toHaveAttribute('href', '/events');
  expect(screen.getByText(/Jan 2030.* to .*Jan 2030/)).toBeInTheDocument();
  expect(screen.getByText('Hall A')).toBeInTheDocument();
  expect(screen.getByText('4 of 10 registered, 6 left')).toBeInTheDocument();
  expect(screen.getByText('Career')).toBeInTheDocument();
  expect(request.mock.calls[0][0]).toBe('/api/events/12');
});

test('shows a cancelled event with its reason', async () => {
  vi.stubGlobal(
    'fetch',
    vi
      .fn()
      .mockResolvedValue(
        reply(200, { ...event, status: 'Cancelled', cancellation_reason: 'Venue closed' }),
      ),
  );
  visit('/events/12');
  expect(await screen.findByRole('status')).toHaveTextContent('Reason: Venue closed');
});

test('shows a message when the event does not exist', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(reply(404, { error: { code: 'not_found', message: 'No.' } })),
  );
  visit('/events/99');
  expect(await screen.findByRole('alert')).toHaveTextContent('does not exist');
  expect(screen.getByRole('link', { name: /Back to events/ })).toHaveAttribute('href', '/events');
});

test('offers Save to To-Do only to a signed-in user on a Published event', async () => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(reply(200, event)));
  visit('/events/12');
  await screen.findByRole('heading', { name: 'Career Fair' });
  expect(screen.queryByRole('button', { name: /to-do/i })).not.toBeInTheDocument();
});

test('shows Save to To-Do for a signed-in user and posts the event link', async () => {
  window.localStorage.setItem('campushub.token', 'tok');
  const request = vi
    .fn()
    .mockResolvedValueOnce(reply(200, event))
    .mockResolvedValueOnce(reply(201, { id: 1 }));
  vi.stubGlobal('fetch', request);
  visit('/events/12');
  await screen.findByRole('heading', { name: 'Career Fair' });
  screen.getByRole('button', { name: /to-do/i }).click();
  (await screen.findByRole('button', { name: 'Add to list' })).click();
  expect(await screen.findByText('Saved to your To-Do list.')).toBeInTheDocument();
  const [url, init] = request.mock.calls[1];
  expect(String(url)).toContain('/api/students/me/todos');
  expect(JSON.parse(init.body).relatedEventId).toBe(12);
});

test('hides Save to To-Do on a cancelled event', async () => {
  window.localStorage.setItem('campushub.token', 'tok');
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(reply(200, { ...event, status: 'Cancelled' })));
  visit('/events/12');
  await screen.findByRole('heading', { name: 'Career Fair' });
  expect(screen.queryByRole('button', { name: /to-do/i })).not.toBeInTheDocument();
});

test('TC-105 falls back once when the remote event banner cannot load', async () => {
  const image_url = 'https://example.org/unavailable.jpg';
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(reply(200, { ...event, image_url })));
  visit('/events/12');
  const banner = await screen.findByRole('presentation');
  expect(banner).toHaveAttribute('src', image_url);
  fireEvent.error(banner);
  expect(banner).toHaveAttribute('src', '/campus.svg');
  const changes = new MutationObserver(() => {});
  changes.observe(banner, { attributes: true, attributeFilter: ['src'] });
  fireEvent.error(banner);
  expect(changes.takeRecords()).toHaveLength(0);
  changes.disconnect();
});
