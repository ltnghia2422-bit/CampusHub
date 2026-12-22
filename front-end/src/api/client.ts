import { clearToken, getToken } from './tokenStorage';

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly fields?: Record<string, string>;
  readonly retryAfterSeconds?: number;

  constructor(
    status: number,
    code: string,
    message: string,
    fields?: Record<string, string>,
    retryAfterSeconds?: number,
  ) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.fields = fields;
    this.retryAfterSeconds = retryAfterSeconds;
  }
}

type ApiInit = Omit<RequestInit, 'body' | 'credentials'> & { json?: unknown };

let onUnauthenticated = (sessionEnded: boolean) => {
  if (window.location.pathname === '/login') return;
  const back = encodeURIComponent(window.location.pathname + window.location.search);
  window.location.assign('/login?returnTo=' + back + (sessionEnded ? '&notice=session-ended' : ''));
};

/** Lets the app route to the login page without a hard reload (for example via react-router). */
export function setUnauthenticatedHandler(handler: (sessionEnded: boolean) => void): void {
  onUnauthenticated = handler;
}

export async function apiFetch<T = unknown>(path: string, init: ApiInit = {}): Promise<T> {
  const { json, headers, ...rest } = init;
  const h = new Headers(headers);
  const token = getToken();
  if (token) h.set('Authorization', 'Bearer ' + token);
  if (json !== undefined) h.set('Content-Type', 'application/json');

  let res: Response;
  try {
    res = await fetch(path, {
      ...rest,
      headers: h,
      credentials: 'omit',
      body: json === undefined ? undefined : JSON.stringify(json),
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') throw err;
    throw new ApiError(
      0,
      'network_error',
      'Connection lost. Check the current state before retrying.',
    );
  }

  if (res.ok) return (res.status === 204 ? undefined : await res.json()) as T;

  let code = 'unknown_error';
  let message = 'Request failed.';
  let fields: Record<string, string> | undefined;
  let retryAfterSeconds: number | undefined;
  try {
    const body = await res.json();
    code = body?.error?.code ?? code;
    message = body?.error?.message ?? message;
    fields = body?.error?.fields;
    const wait = body?.error?.retryAfterSeconds;
    retryAfterSeconds = typeof wait === 'number' ? wait : undefined;
  } catch {
    /* non-JSON error body */
  }

  // The session is over when the token is rejected (401, except wrong credentials at login)
  // or when the account was disabled (403 account_disabled). Clear it and ask for a new
  // sign-in. Never resend the request: a write may be replayed against a new session.
  // 401 invalid_credentials and 403 forbidden keep the user where they are.
  const sessionEnded =
    (res.status === 401 && code !== 'invalid_credentials') ||
    (res.status === 403 && code === 'account_disabled');
  if (sessionEnded) {
    clearToken();
    const showNotice =
      res.status === 401 && !!token && path !== '/api/auth/logout' && path !== '/api/auth/login';
    onUnauthenticated(showNotice);
  }
  throw new ApiError(res.status, code, message, fields, retryAfterSeconds);
}
