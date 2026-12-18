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
for (const path of [attendance, '/organizer/events/7/stats', '/organizer/stats']) {
  test.each([401, 403])('%i response on ' + path + ' respects session state', async (status) => {
    const request = vi.fn().mockResolvedValue(new Response(null, { status }));
    vi.stubGlobal('fetch', request);
    visit(path);
    const error = await screen.findByRole('alert');
    expect(error).toHaveTextContent(
      status === 401 ? /Could not load/ : /Only the event owner|do not have permission/,
    );
    expect(request).toHaveBeenCalledTimes(1);
    expect(request.mock.calls[0][1].headers.get('Authorization')).toBe('Bearer session');
    expect(getToken()).toBe(status === 401 ? null : 'session');
    expect(signIn).toHaveBeenCalledTimes(status === 401 ? 1 : 0);
  });
}
test.each([401, 403])(
  'attendance PATCH %i hides stale data without replay or a second login prompt',
  async (status) => {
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
      .mockResolvedValueOnce(new Response(null, { status }));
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
    expect(init.headers.get('Authorization')).toBe('Bearer session');
    expect(signIn).toHaveBeenCalledTimes(status === 401 ? 1 : 0);
    expect(getToken()).toBe(status === 401 ? null : 'session');
  },
);
