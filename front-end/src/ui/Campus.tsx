import { useContext, type ReactNode } from 'react';
import { Link } from 'react-router-dom';
import { AuthContext } from '../auth/AuthContext';

export function AccountLayout({ children }: { children: ReactNode }) {
  return (
    <main className="account-layout">
      <div className="campus-art">
        <div>
          <h2>
            Campus life,
            <br />
            <span>in one place.</span>
          </h2>
          <p>Join events, follow organizers and keep track of your plans.</p>
        </div>
        <img src="/campus.svg" alt="" />
      </div>
      <div className="account-form">{children}</div>
    </main>
  );
}

export function Home() {
  const session = useContext(AuthContext);
  const user = session?.user;
  return (
    <main className="home">
      <div className="campus-art">
        <div>
          <h1>
            Campus<span>Hub</span>
          </h1>
          <p>
            {user
              ? 'Manage your campus activities and preferences.'
              : 'Join campus events and keep your study plans together.'}
          </p>
          {!session?.loading && !user && (
            <Link className="primary" to="/register">
              Create account <span aria-hidden="true">→</span>
            </Link>
          )}
        </div>
        <img src="/campus.svg" alt="" />
      </div>
      {!session?.loading && (
        <nav aria-label="Quick links" className="shortcuts">
          {user ? (
            <>
              {user.isStudent && (
                <Link to="/student/todos">
                  <strong>Study Corner</strong>Organize your tasks by term.
                </Link>
              )}
              {user.canOrganize && (
                <Link to="/organizer/stats">
                  <strong>Statistics</strong>Check event registrations.
                </Link>
              )}
              {user.canAdminister && (
                <Link to="/admin/accounts">
                  <strong>Accounts</strong>Manage access and organizer requests.
                </Link>
              )}
              <Link to="/settings/notifications">
                <strong>Notifications</strong>Choose your email preferences.
              </Link>
            </>
          ) : (
            <Link to="/login">
              <strong>Sign in</strong>Continue with your CampusHub account.
            </Link>
          )}
        </nav>
      )}
    </main>
  );
}
