import { Link, useNavigate } from 'react-router-dom';

import { useAuth } from '../auth/useAuth';

export function Header() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function signOut() {
    await logout();
    navigate('/login', { replace: true });
  }

  return (
    <header className="flex items-center justify-between border-b border-slate-200 px-6 py-3">
      <Link to="/" className="font-semibold">
        CampusHub
      </Link>
      <nav aria-label="Account" className="flex items-center gap-4 text-sm">
        {user ? (
          <>
            <span>{user.fullName}</span>
            <button
              type="button"
              onClick={() => void signOut()}
              className="rounded-lg border border-slate-300 px-3 py-1"
            >
              Log Out
            </button>
          </>
        ) : (
          <>
            <Link to="/login" className="underline">
              Sign in
            </Link>
            <Link to="/register" className="underline">
              Register
            </Link>
          </>
        )}
      </nav>
    </header>
  );
}
