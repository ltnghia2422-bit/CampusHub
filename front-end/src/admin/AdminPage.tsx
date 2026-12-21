import { useState } from 'react';
import { AccountsPage } from './AccountsPage';
import { NoticesTab } from './NoticesTab';
import { OrganizerRequests } from './OrganizerRequests';
import { TagsTab } from './TagsTab';

type Tab = 'accounts' | 'requests' | 'tags' | 'notices';

export function AdminPage({ initialTab = 'accounts' }: { initialTab?: Tab }) {
  const [tab, setTab] = useState<Tab>(initialTab);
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
        <button
          type="button"
          role="tab"
          aria-selected={tab === 'tags'}
          className={tabClass('tags')}
          onClick={() => setTab('tags')}
        >
          Tags
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === 'notices'}
          className={tabClass('notices')}
          onClick={() => setTab('notices')}
        >
          Notices
        </button>
      </div>
      {tab === 'accounts' && <AccountsPage />}
      {tab === 'requests' && <OrganizerRequests />}
      {tab === 'tags' && <TagsTab />}
      {tab === 'notices' && <NoticesTab />}
    </div>
  );
}
