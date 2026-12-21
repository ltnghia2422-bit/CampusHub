import { render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, test, vi } from 'vitest';
import { AuthContext } from '../src/auth/AuthContext';
import { Home } from '../src/ui/Campus';
import { Header } from '../src/ui/Header';

vi.mock('../src/api/client', () => ({ apiFetch: vi.fn().mockResolvedValue({ items: [] }) }));
function renderHome(canAdminister = false, canOrganize = false) {
  const user = {
    id: 1,
    email: 'demo@example.test',
    fullName: 'Test Student',
    status: 'Active',
    mssv: null,
    isStudent: true,
    canOrganize,
    canAdminister,
  };
  render(
    <MemoryRouter>
      <AuthContext.Provider value={{ user, loading: false, login: vi.fn(), logout: vi.fn() }}>
        <Header />
        <Home />
      </AuthContext.Provider>
    </MemoryRouter>,
  );
  return within(screen.getByRole('navigation', { name: 'Quick links' }));
}
test('shows student shortcuts without organizer or account administration links', () => {
  const links = renderHome();
  expect(links.getByRole('link', { name: /Study Corner/ })).toHaveAttribute(
    'href',
    '/student/todos',
  );
  expect(links.getByRole('link', { name: /Notifications/ })).toHaveAttribute(
    'href',
    '/notifications',
  );
  expect(screen.queryByRole('link', { name: /Statistics|Accounts/ })).not.toBeInTheDocument();
});
test('keeps organizer and administrator shortcuts independent', () => {
  const links = renderHome(false, true);
  expect(links.getByRole('link', { name: /Statistics/ })).toHaveAttribute(
    'href',
    '/organizer/stats',
  );
  expect(screen.queryByRole('link', { name: /Accounts/ })).not.toBeInTheDocument();
});
test('links administrators to account management in both navigation areas', () => {
  renderHome(true, false);
  const links = screen.getAllByRole('link', { name: /Accounts/ });
  expect(links).toHaveLength(2);
  for (const link of links) expect(link).toHaveAttribute('href', '/admin/accounts');
  expect(screen.queryByRole('link', { name: /Statistics/ })).not.toBeInTheDocument();
});

test('shows Organizer request link to users without Organizer access', () => {
  const links = renderHome();
  expect(
    links.getByRole('link', { name: /Become an Organizer/ }),
  ).toHaveAttribute('href', '/organizer/request');
});

test('does not show Organizer request link to Organizers', () => {
  const links = renderHome(false, true);
  expect(
    links.queryByRole('link', { name: /Become an Organizer/ }),
  ).not.toBeInTheDocument();
});

test('does not show Organizer request link to administrators', () => {
  const links = renderHome(true, false);
  expect(
    links.queryByRole('link', { name: /Become an Organizer/ }),
  ).not.toBeInTheDocument();
});