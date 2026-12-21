import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { expect, test, vi, beforeEach } from 'vitest';
import { apiFetch } from '../src/api/client';
vi.mock('../src/api/client', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../src/api/client')>()),
  apiFetch: vi.fn(),
}));
const api = vi.mocked(apiFetch);
beforeEach(() => {
  api.mockReset();
});
import { ReviewQueue } from '../src/admin/ReviewQueue';
test('shows revisions and resets paging on status filter', async () => {
  api
    .mockResolvedValueOnce({
      page: 2,
      pageSize: 10,
      total: 11,
      items: [
        {
          id: 9,
          kind: 'PublishedRevision',
          proposedTitle: 'Fair',
          submittedAt: '2026-12-24T00:00:00Z',
          status: 'PendingReview',
          ownerName: 'Student club',
        },
      ],
    })
    .mockResolvedValueOnce({ page: 1, pageSize: 10, total: 0, items: [] });
  render(
    <MemoryRouter initialEntries={['/admin/reviews?page=2']}>
      <ReviewQueue />
    </MemoryRouter>,
  );
  expect(await screen.findByRole('link', { name: 'Review Fair' })).toHaveAttribute(
    'href',
    '/admin/reviews/9?page=2',
  );
  expect(screen.getByText(/Revision/)).toBeVisible();
  fireEvent.change(screen.getByLabelText('Review status'), { target: { value: 'Rejected' } });
  expect(await screen.findByText('No submissions in this view.')).toBeVisible();
  expect(api).toHaveBeenLastCalledWith(
    '/api/admin/reviews?page=1&status=Rejected',
    expect.anything(),
  );
});
