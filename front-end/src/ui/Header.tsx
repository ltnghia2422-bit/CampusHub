import { Link, NavLink, useNavigate } from 'react-router-dom';

import { InboxLink } from '../notifications/Inbox';
import { useAuth } from '../auth/useAuth';

export function Header() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function signOut() {
    await logout();
    navigate('/login', { replace: true });
  }

  return (
    <header className="site-header">
      <div className="bar">
        <Link to="/" className="brand">
          <img width="38" height="38" src="/mark.svg" alt="" />
          Campus<span>Hub</span>
        </Link>
        <nav aria-label="Account" className="flex items-center gap-4 text-sm">
          {user ? (
            <>
              {!user.canOrganize && !user.canAdminister && (
                <NavLink to="/organizer/request">Request Organizer</NavLink>
              )}
              {user.isStudent && <NavLink to="/student/todos">Study Corner</NavLink>}
              {user.canOrganize && <NavLink to="/organizer/events">Manage events</NavLink>}
              {user.canOrganize && <NavLink to="/organizer/stats">Statistics</NavLink>}
              {user.canAdminister && <NavLink to="/admin/reviews">Reviews</NavLink>}
              {user.canAdminister && <NavLink to="/admin/accounts">Accounts</NavLink>}
              <InboxLink key={user.id} />
              <span className="member">
                <span aria-hidden="true" className="avatar">
                  {Array.from(user.fullName)[0]}
                </span>
                <span>{user.fullName}</span>
              </span>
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
              <NavLink to="/login" className="underline">
                Sign in
              </NavLink>
              <NavLink to="/register" className="primary">
                Register
              </NavLink>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
