import { render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import { clearToken, setToken } from '../src/api/tokenStorage';
import { AuthProvider } from '../src/auth/AuthContext';
import { RequireAdmin } from '../src/auth/RequireAdmin';

const me = (canAdminister: boolean) => ({
  id: 1,
  email: 'a@b.vn',
  fullName: 'An Nguyen',
  status: 'Active',
  mssv: null,
  isStudent: false,
  canOrganize: false,
  canAdminister,
});

function Where() {
  const location = useLocation();
  return (
    <p>
      Login page {location.pathname}
      {location.search}
    </p>
  );
}

function visit() {
  render(
    <MemoryRouter initialEntries={['/admin/accounts']}>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<Where />} />
          <Route
            path="/admin/accounts"
            element={
              <RequireAdmin>
                <p>Admin area</p>
              </RequireAdmin>
            }
          />
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  );
}

beforeEach(() => clearToken());
afterEach(() => {
  clearToken();
  vi.unstubAllGlobals();
});

test('a guest is sent to sign in and brought back afterwards', async () => {
  vi.stubGlobal('fetch', vi.fn());
  visit();
  expect(
    await screen.findByText(/Login page \/login\?returnTo=%2Fadmin%2Faccounts/),
  ).toBeInTheDocument();
});

test('a signed-in user who is not an Admin sees a permission message', async () => {
  setToken('tok');
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(new Response(JSON.stringify(me(false)), { status: 200 })),
  );
  visit();
  expect(await screen.findByRole('alert')).toHaveTextContent('do not have permission');
  expect(screen.queryByText('Admin area')).not.toBeInTheDocument();
});

test('an Admin sees the page', async () => {
  setToken('tok');
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(new Response(JSON.stringify(me(true)), { status: 200 })),
  );
  visit();
  expect(await screen.findByText('Admin area')).toBeInTheDocument();
});
