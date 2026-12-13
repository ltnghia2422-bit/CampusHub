import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, test } from 'vitest';

import { App } from '../src/App';

test('shows the application name on the home route', () => {
  render(
    <MemoryRouter>
      <App />
    </MemoryRouter>,
  );

  expect(screen.getByRole('heading', { name: 'CampusHub' })).toBeInTheDocument();
});
