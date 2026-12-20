import { useState } from 'react';

import { AccountsPage } from './AccountsPage';
import { OrganizerRequests } from './OrganizerRequests';

type Tab = 'accounts' | 'requests';

export function AdminPage() {
  const [tab, setTab] = useState<Tab>('accounts');
  const tabClass = (name: Tab) =>
    'rounded-lg border px-3 py-2 ' +
    (tab === name ? 'bg-slate-900 text-white' : 'border-slate-300');
  return (
    <div>
      <div
        role="tablist"
        aria-label="Admin sections"
        className="mx-auto flex max-w-5xl gap-2 px-6 pt-6"
      >
        <button
          type="button"
          role="tab"
          aria-selected={tab === 'accounts'}
          className={tabClass('accounts')}
          onClick={() => setTab('accounts')}
        >
          Accounts
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === 'requests'}
          className={tabClass('requests')}
          onClick={() => setTab('requests')}
        >
          Organizer requests
        </button>
      </div>
      {tab === 'accounts' ? <AccountsPage /> : <OrganizerRequests />}
    </div>
  );
}
