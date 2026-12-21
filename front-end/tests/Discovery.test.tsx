import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, test, vi } from 'vitest';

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
