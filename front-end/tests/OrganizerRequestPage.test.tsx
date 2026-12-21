import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, expect, test, vi } from 'vitest';

import { AuthContext } from '../src/auth/AuthContext';
import { OrganizerRequestPage } from '../src/auth/OrganizerRequestPage';

const student = {
  id: 7,
  email: 'an@example.vn',
  fullName: 'An Nguyen',
  status: 'Active',
  mssv: '24127111',
  isStudent: true,
  canOrganize: false,
  canAdminister: false,
};

function reply(status: number, body: unknown) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function visit() {
  render(
    <MemoryRouter>
      <AuthContext.Provider
        value={{
          user: student,
          loading: false,
          login: vi.fn(),
          logout: vi.fn(),
        }}
      >
        <OrganizerRequestPage />
      </AuthContext.Provider>
    </MemoryRouter>,
  );
}

afterEach(() => vi.unstubAllGlobals());

test('shows the Organizer request form', () => {
  visit();

  expect(screen.getByRole('heading', { name: 'Request Organizer access' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Submit request' })).toBeInTheDocument();
});

test('submits a request and displays its status', async () => {
  const request = vi.fn().mockResolvedValue(
    reply(201, {
      id: 3,
      status: 'Pending',
      note: 'I run the AI club',
      submittedAt: '2026-12-21T09:00:00+07:00',
      decisionNote: null,
      decidedAt: null,
    }),
  );
  vi.stubGlobal('fetch', request);

  visit();

  fireEvent.change(screen.getByLabelText('Why do you want to become an Organizer?'), {
    target: { value: 'I run the AI club' },
  });
  fireEvent.click(screen.getByRole('button', { name: 'Submit request' }));

  expect(await screen.findByText('Pending')).toBeInTheDocument();
  expect(screen.getByText(/Your note:.*I run the AI club/)).toBeInTheDocument();

  expect(request).toHaveBeenCalledWith(
    '/api/auth/organizer-requests',
    expect.objectContaining({
      method: 'POST',
      body: JSON.stringify({ note: 'I run the AI club' }),
    }),
  );
});

test('shows an API error when submission fails', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(
      reply(409, {
        error: {
          code: 'already_organizer',
          message: 'You are already an Organizer.',
        },
      }),
    ),
  );

  visit();

  fireEvent.click(screen.getByRole('button', { name: 'Submit request' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('You are already an Organizer.');
});

test('preserves the request route while the session is restored', () => {
  function page(loading: boolean) {
    return (
      <MemoryRouter initialEntries={['/organizer/request']}>
        <AuthContext.Provider
          value={{ user: loading ? null : student, loading, login: vi.fn(), logout: vi.fn() }}
        >
          <Routes>
            <Route path="/organizer/request" element={<OrganizerRequestPage />} />
            <Route path="/login" element={<p>Unexpected redirect</p>} />
          </Routes>
        </AuthContext.Provider>
      </MemoryRouter>
    );
  }

  const view = render(page(true));
  expect(screen.queryByText('Unexpected redirect')).not.toBeInTheDocument();
  view.rerender(page(false));
  expect(screen.getByRole('button', { name: 'Submit request' })).toBeInTheDocument();
});
