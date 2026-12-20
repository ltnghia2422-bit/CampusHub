import { createContext, useCallback, useEffect, useMemo, useState, type ReactNode } from 'react';

import { apiFetch } from '../api/client';
import { clearToken, getToken, setToken } from '../api/tokenStorage';
import type { LoginResponse, Me } from './types';

export type AuthState = {
  user: Me | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<Me>;
  logout: () => Promise<void>;
};

export const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<Me | null>(null);
  const [loading, setLoading] = useState(() => getToken() !== null);

  useEffect(() => {
    if (getToken() === null) return;
    const ctl = new AbortController();
    apiFetch<Me>('/api/auth/me', { signal: ctl.signal })
      .then((me) => setUser(me))
      .catch(() => undefined)
      .finally(() => {
        if (!ctl.signal.aborted) setLoading(false);
      });
    return () => ctl.abort();
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const res = await apiFetch<LoginResponse>('/api/auth/login', {
      method: 'POST',
      json: { email, password },
    });
    setToken(res.accessToken);
    setUser(res.user);
    return res.user;
  }, []);

  const logout = useCallback(async () => {
    try {
      await apiFetch('/api/auth/logout', { method: 'POST' });
    } catch {
      // The token may already be invalid; the local session ends either way.
    }
    clearToken();
    setUser(null);
  }, []);

  const value = useMemo(() => ({ user, loading, login, logout }), [user, loading, login, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
