import { AccountLayout } from '../ui/Campus';
import { useEffect, useState, type FormEvent } from 'react';
import { Link, Navigate, useSearchParams } from 'react-router-dom';

import { ApiError } from '../api/client';
import { useAuth } from './useAuth';

const input = 'w-full rounded-lg border border-slate-300 px-3 py-2';

// Only same-site paths are accepted, so a crafted link cannot send the user elsewhere.
function safeReturnTo(value: string | null): string {
  return value && value.startsWith('/') && !value.startsWith('//') ? value : '/';
}

function messageFor(err: unknown): string {
  if (err instanceof ApiError) {
    if (err.code === 'invalid_credentials') return 'Email or password is incorrect.';
    if (err.code === 'account_locked') {
      const minutes = Math.max(1, Math.ceil((err.retryAfterSeconds ?? 900) / 60));
      return `Too many failed attempts. Try again in ${minutes} minute${minutes === 1 ? '' : 's'}.`;
    }
    if (err.code === 'account_disabled')
      return 'This account has been disabled. Contact an administrator.';
    if (err.status === 0) return 'Cannot reach the server. Check your connection and try again.';
    if (err.status === 422) return 'Please check the email and password you entered.';
  }
  return 'Could not sign in. Please try again.';
}

export function LoginPage() {
  const { user, loading, login } = useAuth();
  const [params, setParams] = useSearchParams();
  const [sessionEnded, setSessionEnded] = useState(params.get('notice') === 'session-ended');
  // Consume the notice so refresh and Back do not replay an old message.
  useEffect(() => {
    if (params.get('notice') !== 'session-ended') return;
    const next = new URLSearchParams(params);
    next.delete('notice');
    setParams(next, { replace: true });
  }, [params, setParams]);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  if (loading) return <p className="p-6">Loading…</p>;
  if (user) return <Navigate to={safeReturnTo(params.get('returnTo'))} replace />;

  async function submit(e: FormEvent) {
    e.preventDefault();
    setSessionEnded(false);
    if (!email.trim() || !password) {
      setError('Enter your email and password.');
      return;
    }
    setBusy(true);
    setError('');
    try {
      await login(email.trim(), password);
    } catch (err) {
      setError(messageFor(err));
      setBusy(false);
    }
  }

  return (
    <AccountLayout>
      <h1 className="text-2xl font-semibold">Sign in</h1>
      {sessionEnded ? (
        <p role="status">Your session has ended. Sign in again to continue.</p>
      ) : (
        <p>Welcome back to CampusHub.</p>
      )}
      <form onSubmit={submit} className="mt-6 space-y-4" noValidate>
        <div>
          <label htmlFor="email" className="mb-1 block text-sm font-medium">
            Email
          </label>
          <input
            placeholder="you@example.com"
            id="email"
            type="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className={input}
          />
        </div>
        <div>
          <label htmlFor="password" className="mb-1 block text-sm font-medium">
            Password
          </label>
          <input
            placeholder="Enter your password"
            id="password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={input}
          />
        </div>
        {error && (
          <p role="alert" className="text-sm text-red-700">
            {error}
          </p>
        )}
        <button
          type="submit"
          disabled={busy}
          className="w-full rounded-lg bg-slate-900 px-3 py-2 text-white disabled:opacity-50"
        >
          {busy ? 'Signing in…' : 'Sign in'}
        </button>
      </form>
      <p className="mt-4 text-sm">
        No account?{' '}
        <Link to="/register" className="underline">
          Register
        </Link>
      </p>
    </AccountLayout>
  );
}
