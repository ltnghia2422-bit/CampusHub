import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import { setUnauthenticatedHandler } from '../src/api/client';
import { clearToken, getToken, setToken } from '../src/api/tokenStorage';
import { AuthProvider } from '../src/auth/AuthContext';
import { LoginPage } from '../src/auth/LoginPage';
import { RegisterPage } from '../src/auth/RegisterPage';
import { Header } from '../src/ui/Header';

const user = {
  id: 1,
  email: 'a@b.vn',
  fullName: 'An Nguyen',
  status: 'Active',
  mssv: null,
  isStudent: false,
  canOrganize: false,
  canAdminister: false,
};

function reply(status: number, body?: unknown) {
  return new Response(body === undefined ? null : JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function visit(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <Header />
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/done" element={<p>Home page</p>} />
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  );
}

function type(label: string, value: string) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
}

beforeEach(() => {
  clearToken();
  setUnauthenticatedHandler(() => undefined);
});
afterEach(() => {
  clearToken();
  vi.unstubAllGlobals();
});

test('a session notice gives way to current form feedback', () => {
  visit('/login?notice=session-ended');
  expect(screen.getByRole('status')).toHaveTextContent(
    'Your session has ended. Sign in again to continue.',
  );
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));
  expect(screen.queryByText(/session has ended/)).not.toBeInTheDocument();
  expect(screen.getByRole('alert')).toHaveTextContent('Enter your email and password.');
});

test('a guest returning to a protected page does not see a session notice', () => {
  visit('/login?returnTo=/done');
  expect(screen.queryByText(/session has ended/)).not.toBeInTheDocument();
});

test('login with empty fields shows an error and sends nothing', () => {
  const request = vi.fn();
  vi.stubGlobal('fetch', request);
  visit('/login');
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));
  expect(screen.getByRole('alert')).toHaveTextContent('Enter your email and password.');
  expect(request).not.toHaveBeenCalled();
});

test('login success stores the token and goes to returnTo', async () => {
  const request = vi.fn().mockResolvedValue(
    reply(200, {
      accessToken: 'tok',
      tokenType: 'Bearer',
      expiresAt: '2026-12-21T00:00:00Z',
      user,
    }),
  );
  vi.stubGlobal('fetch', request);
  visit('/login?returnTo=/done&notice=session-ended');
  type('Email', ' a@b.vn ');
  type('Password', 'secret123');
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));
  expect(await screen.findByText('Home page')).toBeInTheDocument();
  expect(getToken()).toBe('tok');
  expect(JSON.parse(request.mock.calls[0][1].body)).toEqual({
    email: 'a@b.vn',
    password: 'secret123',
  });
});

test('login ignores an external returnTo', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(
      reply(200, {
        accessToken: 'tok',
        tokenType: 'Bearer',
        expiresAt: '2026-12-21T00:00:00Z',
        user,
      }),
    ),
  );
  visit('/login?returnTo=//evil.example');
  type('Email', 'a@b.vn');
  type('Password', 'secret123');
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));
  await waitFor(() => expect(getToken()).toBe('tok'));
  expect(screen.queryByText('Home page')).not.toBeInTheDocument();
});

test('login with wrong credentials shows an error and keeps no token', async () => {
  vi.stubGlobal(
    'fetch',
    vi
      .fn()
      .mockResolvedValue(reply(401, { error: { code: 'invalid_credentials', message: 'No.' } })),
  );
  visit('/login');
  type('Email', 'a@b.vn');
  type('Password', 'wrong');
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('Email or password is incorrect.');
  expect(getToken()).toBeNull();
});

test('register checks the form before calling the API', () => {
  const request = vi.fn();
  vi.stubGlobal('fetch', request);
  visit('/register');
  type('Full name', 'An');
  type('Email', 'not-an-email');
  type('Password', 'abc12345');
  type('Confirm password', 'different1');
  fireEvent.click(screen.getByRole('button', { name: 'Create account' }));
  expect(screen.getByText('Enter a valid email address.')).toBeInTheDocument();
  expect(screen.getByText('Passwords do not match.')).toBeInTheDocument();
  expect(request).not.toHaveBeenCalled();
});

test('register success shows the confirmation', async () => {
  const request = vi.fn().mockResolvedValue(reply(201, user));
  vi.stubGlobal('fetch', request);
  visit('/register');
  type('Full name', ' An Nguyen ');
  type('Email', 'a@b.vn');
  type('Password', 'abc12345');
  type('Confirm password', 'abc12345');
  fireEvent.click(screen.getByRole('button', { name: 'Create account' }));
  expect(await screen.findByRole('status')).toHaveTextContent('You can now sign in.');
  expect(JSON.parse(request.mock.calls[0][1].body)).toEqual({
    email: 'a@b.vn',
    fullName: 'An Nguyen',
    password: 'abc12345',
  });
});

test('register shows an email that is already taken', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(reply(409, { error: { code: 'email_taken', message: 'Taken.' } })),
  );
  visit('/register');
  type('Full name', 'An');
  type('Email', 'a@b.vn');
  type('Password', 'abc12345');
  type('Confirm password', 'abc12345');
  fireEvent.click(screen.getByRole('button', { name: 'Create account' }));
  expect(await screen.findByText('This email is already registered.')).toBeInTheDocument();
});

test('register maps server field errors onto the fields', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(
      reply(422, {
        error: {
          code: 'validation_error',
          message: 'Invalid request.',
          fields: [
            { field: 'body.fullName', message: 'Value error, Full name must not be blank.' },
          ],
        },
      }),
    ),
  );
  visit('/register');
  type('Full name', 'An');
  type('Email', 'a@b.vn');
  type('Password', 'abc12345');
  type('Confirm password', 'abc12345');
  fireEvent.click(screen.getByRole('button', { name: 'Create account' }));
  expect(await screen.findByText('Full name must not be blank.')).toBeInTheDocument();
});

test('Log Out ends the session and returns to the sign-in page', async () => {
  setToken('tok');
  const request = vi.fn((path: string) =>
    Promise.resolve(path.endsWith('/me') ? reply(200, user) : reply(204)),
  );
  vi.stubGlobal('fetch', request);
  visit('/done');
  fireEvent.click(await screen.findByRole('button', { name: 'Log Out' }));
  expect(await screen.findByRole('heading', { name: 'Sign in' })).toBeInTheDocument();
  expect(getToken()).toBeNull();
  expect(request.mock.calls.some(([path]) => String(path).endsWith('/logout'))).toBe(true);
});

test('a locked account shows how long to wait and keeps no token', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(
      reply(429, {
        error: { code: 'account_locked', message: 'Locked.', retryAfterSeconds: 601 },
      }),
    ),
  );
  visit('/login');
  type('Email', 'a@b.vn');
  type('Password', 'whatever1');
  fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));
  expect(await screen.findByRole('alert')).toHaveTextContent(
    'Too many failed attempts. Try again in 11 minutes.',
  );
  expect(getToken()).toBeNull();
});
