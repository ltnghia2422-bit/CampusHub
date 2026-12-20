import type { ReactNode } from 'react';
import { Navigate, useLocation } from 'react-router-dom';

import { useAuth } from './useAuth';

export function RequireAdmin({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) return <p className="p-6">Loading…</p>;
  if (!user) {
    const back = encodeURIComponent(location.pathname + location.search);
    return <Navigate to={'/login?returnTo=' + back} replace />;
  }
  if (!user.canAdminister) {
    return (
      <main className="mx-auto max-w-3xl p-6">
        <p role="alert" className="text-red-700">
          You do not have permission to view this page.
        </p>
      </main>
    );
  }
  return <>{children}</>;
}
