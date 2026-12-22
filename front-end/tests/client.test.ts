import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { ApiError, apiFetch, setUnauthenticatedHandler } from '../src/api/client';
import { getToken, setToken } from '../src/api/tokenStorage';

const fetchMock = vi.fn();

function reply(status: number, body?: unknown) {
  fetchMock.mockResolvedValueOnce(
    new Response(body === undefined ? null : JSON.stringify(body), { status }),
  );
}

describe('apiFetch', () => {
  const handler = vi.fn();
  beforeEach(() => {
    fetchMock.mockReset();
    handler.mockReset();
    vi.stubGlobal('fetch', fetchMock);
    window.localStorage.clear();
    setUnauthenticatedHandler(handler);
  });
  afterEach(() => vi.unstubAllGlobals());

  it('adds the Bearer header and keeps the token out of the URL', async () => {
    setToken('abc.def');
    reply(200, { ok: true });
    await apiFetch('/api/events/1/stats');
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe('/api/events/1/stats');
    expect(new Headers(init.headers).get('Authorization')).toBe('Bearer abc.def');
    expect(init.credentials).toBe('omit');
  });

  it('sends no Authorization header without a token', async () => {
    reply(200, {});
    await apiFetch('/api/events/1/stats');
    expect(new Headers(fetchMock.mock.calls[0][1].headers).has('Authorization')).toBe(false);
  });

  it('sends JSON bodies with a content type', async () => {
    reply(200, {});
    await apiFetch('/api/x', { method: 'PATCH', json: { attended: true, expectedCycle: 1 } });
    const init = fetchMock.mock.calls[0][1];
    expect(new Headers(init.headers).get('Content-Type')).toBe('application/json');
    expect(init.body).toBe('{"attended":true,"expectedCycle":1}');
  });

  it('401 clears the session, asks for sign-in and does not resend the write', async () => {
    setToken('expired');
    reply(401, { error: { code: 'invalid_token', message: 'Sign in again.' } });
    await expect(apiFetch('/api/x', { method: 'PATCH', json: {} })).rejects.toMatchObject({
      status: 401,
      code: 'invalid_token',
    });
    expect(getToken()).toBeNull();
    expect(handler).toHaveBeenCalledTimes(1);
    expect(handler).toHaveBeenCalledWith(true);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it.each([
    ['/api/auth/logout', 'old'],
    ['/api/auth/login', 'old'],
    ['/api/auth/me', ''],
  ])('suppresses the session notice for 401 on %s', async (path, token) => {
    if (token) setToken(token);
    reply(401, { error: { code: 'invalid_token', message: 'Sign in again.' } });
    await expect(apiFetch(path)).rejects.toMatchObject({ status: 401 });
    expect(handler).toHaveBeenCalledWith(false);
  });

  it('403 forbidden keeps the session and exposes the error code', async () => {
    setToken('ok');
    reply(403, { error: { code: 'forbidden', message: 'No permission.' } });
    const err = await apiFetch('/api/x').catch((e) => e);
    expect(err).toBeInstanceOf(ApiError);
    expect(err).toMatchObject({ status: 403, code: 'forbidden' });
    expect(getToken()).toBe('ok');
    expect(handler).not.toHaveBeenCalled();
  });

  it('403 account_disabled ends the session', async () => {
    setToken('ok');
    reply(403, { error: { code: 'account_disabled', message: 'Disabled.' } });
    await expect(apiFetch('/api/x')).rejects.toMatchObject({
      status: 403,
      code: 'account_disabled',
    });
    expect(getToken()).toBeNull();
    expect(handler).toHaveBeenCalledWith(false);
  });

  it('401 invalid_credentials (wrong login) does not end the session', async () => {
    setToken('keep');
    reply(401, { error: { code: 'invalid_credentials', message: 'Wrong email or password.' } });
    await expect(apiFetch('/api/auth/login', { method: 'POST', json: {} })).rejects.toMatchObject({
      status: 401,
      code: 'invalid_credentials',
    });
    expect(getToken()).toBe('keep');
    expect(handler).not.toHaveBeenCalled();
  });

  it('503 and 422 surface as ApiError with fields', async () => {
    reply(503, { error: { code: 'service_unavailable', message: 'Not ready.' } });
    await expect(apiFetch('/api/x')).rejects.toMatchObject({ status: 503 });
    reply(422, { error: { code: 'validation_error', message: 'Bad.', fields: { q: 'too long' } } });
    await expect(apiFetch('/api/x')).rejects.toMatchObject({ fields: { q: 'too long' } });
  });

  it('a lost connection becomes network_error', async () => {
    fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'));
    await expect(apiFetch('/api/x')).rejects.toMatchObject({ status: 0, code: 'network_error' });
  });

  it('204 returns undefined and non-JSON errors still throw', async () => {
    reply(204);
    await expect(apiFetch('/api/x')).resolves.toBeUndefined();
    fetchMock.mockResolvedValueOnce(new Response('<html>', { status: 500 }));
    await expect(apiFetch('/api/x')).rejects.toMatchObject({ status: 500, code: 'unknown_error' });
  });
});
