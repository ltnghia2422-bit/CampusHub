import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';

import { DiscoveryPage } from '../src/events/DiscoveryPage';

const card = (id: number, title: string, remaining = 5) => ({
  id,
  owner_id: 3,
  title,
  location: 'Hall A',
  starts_at: '2030-01-10T09:00:00+07:00',
  ends_at: '2030-01-10T12:00:00+07:00',
  capacity: 10,
  registered_count: 10 - remaining,
  remaining_seats: remaining,
  cutoff_at: '2030-01-09T09:00:00+07:00',
  image_url: null,
  status: 'Published',
  tags: [{ id: 7, name: 'Career' }],
});

function reply(status: number, body: unknown) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

const tagList = [
  { id: 7, name: 'Career' },
  { id: 8, name: 'Music' },
];

function stub(events: (path: string) => Response) {
  const request = vi
    .fn()
    .mockImplementation((path: string) =>
      Promise.resolve(path.startsWith('/api/tags') ? reply(200, tagList) : events(path)),
    );
  vi.stubGlobal('fetch', request);
  return request;
}

const eventCalls = (request: ReturnType<typeof vi.fn>) =>
  request.mock.calls.map(([path]) => String(path)).filter((p) => p.startsWith('/api/events'));

function visit(path = '/') {
  render(
    <MemoryRouter initialEntries={[path]}>
      <DiscoveryPage />
    </MemoryRouter>,
  );
}

afterEach(() => vi.unstubAllGlobals());

test('lists events as cards that link to the detail page', async () => {
  stub(() =>
    reply(200, {
      items: [card(1, 'Career Fair'), card(2, 'Rock Night', 0)],
      total: 2,
      page: 1,
      page_size: 10,
      total_pages: 1,
    }),
  );
  visit();
  const link = await screen.findByRole('link', { name: 'Career Fair' });
  expect(link).toHaveAttribute('href', '/events/1');
  expect(screen.getByText('5 of 10 seats left')).toBeInTheDocument();
  expect(screen.getByText('Full')).toBeInTheDocument();
  expect(screen.getByText('2 events found')).toBeInTheDocument();
  expect(screen.queryByRole('navigation', { name: 'Pagination' })).not.toBeInTheDocument();
});

test('searching sends q and goes back to page 1', async () => {
  const request = stub(() =>
    reply(200, { items: [card(1, 'Career Fair')], total: 30, page: 2, total_pages: 3 }),
  );
  visit('/?page=2');
  await screen.findByRole('link', { name: 'Career Fair' });
  fireEvent.change(screen.getByRole('searchbox', { name: 'Search events' }), {
    target: { value: '  fair ' },
  });
  fireEvent.click(screen.getByRole('button', { name: 'Search' }));
  await vi.waitFor(() => expect(eventCalls(request).at(-1)).toBe('/api/events?q=fair'));
});

test('filters are sent to the API and Clear filters resets them', async () => {
  const request = stub(() => reply(200, { items: [], total: 0, page: 1, total_pages: 0 }));
  visit();
  await screen.findByText(/No events match/);
  fireEvent.click(await screen.findByRole('checkbox', { name: 'Career' }));
  fireEvent.click(screen.getByRole('checkbox', { name: /seats left/ }));
  fireEvent.change(screen.getByLabelText('Sort by'), { target: { value: 'remaining_seats_desc' } });
  await vi.waitFor(() => {
    const last = eventCalls(request).at(-1)!;
    expect(last).toContain('tag_ids=7');
    expect(last).toContain('available=true');
    expect(last).toContain('sort_by=remaining_seats_desc');
  });
  fireEvent.click(screen.getByRole('button', { name: 'Clear filters' }));
  await vi.waitFor(() => expect(eventCalls(request).at(-1)).toBe('/api/events'));
});

test('pagination moves between pages', async () => {
  const request = stub((path) =>
    reply(200, {
      items: [card(1, 'Career Fair')],
      total: 25,
      page: path.includes('page=2') ? 2 : 1,
      total_pages: 3,
    }),
  );
  visit();
  await screen.findByText('Page 1 of 3');
  expect(screen.getByRole('button', { name: 'Previous' })).toBeDisabled();
  fireEvent.click(screen.getByRole('button', { name: 'Next' }));
  expect(await screen.findByText('Page 2 of 3')).toBeInTheDocument();
  expect(eventCalls(request).at(-1)).toBe('/api/events?page=2');
});

test('shows an error message when loading fails', async () => {
  stub(() => reply(500, { error: { code: 'server_error', message: 'boom' } }));
  visit();
  expect(await screen.findByRole('alert')).toHaveTextContent('Could not load events');
});

test('shows a hint when the filters are rejected', async () => {
  stub(() => reply(422, { error: { code: 'validation_error', message: 'bad' } }));
  visit('/?start_date=2030-02-01&end_date=2030-01-01');
  expect(await screen.findByRole('alert')).toHaveTextContent('check the filters');
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { test, expect, vi } from 'vitest';
import { apiFetch } from '../src/api/client';
import { Discovery } from '../src/events/Discovery';
vi.mock('../src/api/client', () => ({ apiFetch: vi.fn() }));
const api = vi.mocked(apiFetch);
function show() {
  api.mockReset().mockImplementation(async (path) =>
    path.startsWith('/api/tags')
      ? [
          { id: 6, name: 'Technology' },
          { id: 7, name: 'Workshop' },
        ]
      : { items: [], total_pages: 2 },
  );
  render(
    <MemoryRouter>
      <Discovery />
    </MemoryRouter>,
  );
}
test('applies multiple tag IDs, a keyword and availability, and resets to page one', async () => {
  show();
  fireEvent.click(await screen.findByLabelText('Technology'));
  fireEvent.click(screen.getByLabelText('Workshop'));
  fireEvent.change(screen.getByLabelText('Search events'), { target: { value: ' App ' } });
  fireEvent.click(screen.getByLabelText('Only events with seats left'));
  fireEvent.click(screen.getByText('Search'));
  await screen.findByText('Next');
  fireEvent.click(screen.getByText('Next'));
  expect(api).toHaveBeenCalledWith(
    '/api/events?page=2&q=App&sort_by=starts_at_asc&available=true&tag_ids=6&tag_ids=7',
    expect.anything(),
  );
  expect(screen.getAllByRole('search')).toHaveLength(1);
  fireEvent.click(screen.getByText('Clear filters'));
  expect(screen.getByLabelText('Search events')).toHaveValue('');
  expect(await screen.findByLabelText('Technology')).not.toBeChecked();
  expect(screen.getByText('Previous')).toBeDisabled();
});
test('does not submit an inverted date range', async () => {
  show();
  await screen.findByText('No events to show.');
  fireEvent.change(screen.getByLabelText('Start date'), { target: { value: '2027-03-01' } });
  fireEvent.change(screen.getByLabelText('End date'), { target: { value: '2027-02-01' } });
  fireEvent.click(screen.getByText('Search'));
  expect(screen.getByRole('alert')).toHaveTextContent('End date must');
  expect(api.mock.calls.filter(([url]) => url.startsWith('/api/events'))).toHaveLength(1);
});
test('requests hashtag suggestions without the hash prefix', async () => {
  show();
  fireEvent.change(screen.getByLabelText('Find a tag'), { target: { value: '#work' } });
  await screen.findByText('Workshop');
  expect(api).toHaveBeenCalledWith('/api/tags?q=work', expect.anything());
});
