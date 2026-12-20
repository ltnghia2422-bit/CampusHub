import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, test, vi, beforeEach, afterEach } from 'vitest';
import { App } from '../src/App';
import { setUnauthenticatedHandler } from '../src/api/client';
import { getToken, setToken, clearToken } from '../src/api/tokenStorage';

const signIn = vi.fn();
beforeEach(() => {
  signIn.mockReset();
  setUnauthenticatedHandler(signIn);
  setToken('session');
});
afterEach(() => {
  clearToken();
  vi.unstubAllGlobals();
});
function visit(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
}
const attendance = '/organizer/events/7/attendance';
const failures = [
  { status: 401, code: null, endsSession: true },
  { status: 403, code: null, endsSession: false },
  { status: 403, code: 'account_disabled', endsSession: true },
  { status: 403, code: 'forbidden', endsSession: false },
];

function errorResponse(status: number, code: string | null) {
  return code === null
    ? new Response(null, { status })
    : Response.json({ error: { code, message: 'Access denied' } }, { status });
}

function expectSession(endsSession: boolean) {
  expect(getToken()).toBe(endsSession ? null : 'session');
  expect(signIn).toHaveBeenCalledTimes(endsSession ? 1 : 0);
}

for (const [path, endpoint] of [
  [attendance, '/api/events/7/attendance'],
  ['/organizer/events/7/stats', '/api/events/7/stats'],
  ['/organizer/stats', '/api/organizers/me/stats'],
] as const) {
  test.each(failures)(
    'GET ' + path + ' handles $status ($code)',
    async ({ status, code, endsSession }) => {
      const request = vi.fn().mockResolvedValue(errorResponse(status, code));
      vi.stubGlobal('fetch', request);
      visit(path);
      const error = await screen.findByRole('alert');
      expect(error).toHaveTextContent(
        status === 401 ? /Could not load/ : /Only the event owner|do not have permission/,
      );
      expect(request).toHaveBeenCalledTimes(1);
      const [url, init] = request.mock.calls[0];
      expect(url.split('?')[0]).toBe(endpoint);
      expect(init.method ?? 'GET').toBe('GET');
      expect(init.headers.get('Authorization')).toBe('Bearer session');
      expectSession(endsSession);
    },
  );
}
test.each(failures)(
  'attendance PATCH $status ($code) hides stale data without replay or a second login prompt',
  async ({ status, code, endsSession }) => {
    const request = vi
      .fn()
      .mockResolvedValueOnce(
        Response.json({
          title: 'Fair',
          registered: 1,
          attendedCount: 0,
          total: 1,
          pageSize: 10,
          attendanceRate: null,
          items: [
            { userId: 4, fullName: 'Mai', status: 'Registered', cycleNo: 2, attendedAt: null },
          ],
        }),
      )
      .mockResolvedValueOnce(errorResponse(status, code));
    vi.stubGlobal('fetch', request);
    visit(attendance);
    fireEvent.click(await screen.findByLabelText('Check in Mai'));
    expect(await screen.findByRole('alert')).toHaveTextContent(
      status === 401 ? /sign in again/i : /permission/i,
    );
    expect(screen.queryByRole('checkbox')).not.toBeInTheDocument();
    expect(request).toHaveBeenCalledTimes(2);
    const [url, init] = request.mock.calls[1];
    expect(url).toBe('/api/events/7/participants/4/attendance');
    expect(init.method).toBe('PATCH');
    expect(JSON.parse(init.body)).toEqual({ attended: true, expectedCycle: 2 });
    expect(init.headers.get('Authorization')).toBe('Bearer session');
    expectSession(endsSession);
  },
);
