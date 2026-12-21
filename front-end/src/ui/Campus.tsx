import { EventAgenda } from '../events/EventAgenda';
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
  const organizer = Boolean(user?.canOrganize);
  return (
    <main className="home">
      <div className="campus-art">
        <div>
          {user ? (
            <>
              <p className="role-label">
                {[
                  user.isStudent && 'Student',
                  organizer && 'Organizer',
                  user.canAdminister && 'Admin',
                ]
                  .filter(Boolean)
                  .join(' · ') || 'Member'}
              </p>
              <h1>Welcome, {user.fullName}</h1>
            </>
          ) : (
            <>
              <h1>
                Campus<span>Hub</span>
              </h1>
              <p>Join campus events and keep your study plans together.</p>
            </>
          )}
          {!session?.loading && !user && (
            <div className="guest-actions">
              <Link className="primary" to="/register">
                Create account
              </Link>
              <Link to="/events">Discover events</Link>
            </div>
          )}
        </div>
        <img src="/campus.svg" alt="" />
      </div>
      {!session?.loading && (
        <div className={user ? 'hub-body' : 'guest-body'}>
          {session && <EventAgenda key={String(user?.id)} organizer={organizer} />}
          {user && (
            <nav aria-label="Quick links" className="shortcuts">
              <h2>Quick links</h2>
              {!organizer && !user.canAdminister && (
                <Link to="/organizer/request">
                  <strong>Become an Organizer</strong>
                  Request permission to organize campus events
                </Link>
              )}
              {organizer && (
                <Link to="/organizer/events">
                  <strong>Manage events</strong>Review drafts and published events
                </Link>
              )}
              <Link to="/events">
                <strong>Discover events</strong>Search by date and tag
              </Link>
              {user.mssv && (
                <Link to="/registrations">
                  <strong>My registrations</strong>Review requests and cancellations
                </Link>
              )}
              {user.isStudent && (
                <Link to="/student/todos">
                  <strong>Study Corner</strong>Plan tasks by semester
                </Link>
              )}
              {organizer && (
                <Link to="/organizer/stats">
                  <strong>Statistics</strong>Review registration totals
                </Link>
              )}
              {user.canAdminister && (
                <Link to="/admin/accounts">
                  <strong>Accounts</strong>Manage access and organizer requests
                </Link>
              )}
              <Link to="/notifications">
                <strong>Notifications</strong>Read updates and manage email
              </Link>
            </nav>
          )}
        </div>
      )}
    </main>
  );
}
