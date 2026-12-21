import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';

import { App } from '../src/App';

afterEach(() => vi.unstubAllGlobals());

test('shows the discovery page on the home route', async () => {
  vi.stubGlobal(
    'fetch',
    vi
      .fn()
      .mockImplementation((path: string) =>
        Promise.resolve(
          new Response(
            JSON.stringify(
              path.startsWith('/api/tags') ? [] : { items: [], total: 0, page: 1, total_pages: 0 },
            ),
            { status: 200, headers: { 'Content-Type': 'application/json' } },
          ),
        ),
      ),
  );
  render(
    <MemoryRouter>
      <App />
    </MemoryRouter>,
  );

  expect(screen.getByRole('heading', { name: 'Discover events' })).toBeInTheDocument();
  expect(await screen.findByText(/No events match/)).toBeInTheDocument();
});
