import { useContext, useState } from 'react';

import { ApiError, apiFetch } from '../api/client';
import { AuthContext } from '../auth/AuthContext';

const control = 'rounded-lg border border-slate-300 px-3 py-2 disabled:opacity-50';

type FollowStatus = { organizerId: number; following: boolean };

// Only Students (with a verified MSSV) can follow an Organizer; the API checks it again.
export function FollowButton({
  organizerId,
  initiallyFollowing,
}: {
  organizerId: number;
  initiallyFollowing: boolean;
}) {
  const auth = useContext(AuthContext);
  const [following, setFollowing] = useState(initiallyFollowing);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  if (!auth?.user?.isStudent) return null;

  async function toggle() {
    setBusy(true);
    setError('');
    try {
      const result = await apiFetch<FollowStatus>(
        '/api/notifications/organizers/' + organizerId + '/follow',
        { method: 'PUT', json: { following: !following } },
      );
      setFollowing(result.following);
    } catch (err) {
      if (err instanceof ApiError && (err.status === 404 || err.status === 409)) {
        setError(err.message);
      } else if (err instanceof ApiError && err.status === 403) {
        setError('Only students with a verified MSSV can follow organizers.');
      } else {
        setError('Could not update. Check the current state before trying again.');
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-1">
      <button
        type="button"
        className={control}
        aria-pressed={following}
        disabled={busy}
        onClick={() => void toggle()}
      >
        {following ? 'Following organizer' : 'Follow organizer'}
      </button>
      {error && (
        <p role="alert" className="text-sm text-red-700">
          {error}
        </p>
      )}
    </div>
  );
}
