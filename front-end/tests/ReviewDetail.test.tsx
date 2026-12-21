import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { expect, test, vi, beforeEach } from 'vitest';
import { apiFetch, ApiError } from '../src/api/client';
vi.mock('../src/api/client', async (importOriginal) => ({
  ...(await importOriginal<typeof import('../src/api/client')>()),
  apiFetch: vi.fn(),
}));
const api = vi.mocked(apiFetch);
beforeEach(() => {
  api.mockReset();
});
import { ReviewDetail } from '../src/admin/ReviewDetail';
const time = '2026-12-24T00:00:00Z';
const event = { startsAt: time, endsAt: time, cutoffAt: time, tags: [], title: 'Fair' };
const review = {
  id: 3,
  version: 4,
  kind: 'PublishedRevision',
  status: 'PendingReview',
  submittedAt: time,
  history: [],
  currentEvent: { ...event, title: 'Old' },
  proposedEvent: event,
};
function show() {
  render(
    <MemoryRouter initialEntries={['/review/3']}>
      <Routes>
        <Route path="/review/:reviewId" element={<ReviewDetail />} />
      </Routes>
    </MemoryRouter>,
  );
}
test.each([true, false])('confirms and locks decision %s', async (approve) => {
  const status = approve ? 'Approved' : 'Rejected';
  api
    .mockResolvedValueOnce(review)
    .mockResolvedValueOnce({})
    .mockResolvedValueOnce({ ...review, status });
  show();
  expect(await screen.findByText('Old')).toBeVisible();
  const button = screen.getByText(approve ? 'Approve' : 'Reject');
  fireEvent.change(screen.getByLabelText('Decision note'), { target: { value: '   ' } });
  expect(button).toBeDisabled();
  fireEvent.change(screen.getByLabelText('Decision note'), { target: { value: ' Ready ' } });
  fireEvent.click(button);
  expect(api).toHaveBeenCalledTimes(1);
  fireEvent.click(screen.getByText(approve ? 'Confirm approval' : 'Confirm rejection'));
  expect(await screen.findByText(status)).toBeVisible();
  expect(api).toHaveBeenNthCalledWith(2, '/api/admin/reviews/3/decision', {
    method: 'POST',
    json: { expectedVersion: 4, approve, note: 'Ready' },
  });
  expect(screen.queryByText('Reject')).toBeNull();
});
test('requires reload on conflict without replaying a stale decision', async () => {
  api
    .mockResolvedValueOnce(review)
    .mockRejectedValueOnce(new ApiError(409, 'conflict', 'changed'))
    .mockResolvedValueOnce({ ...review, status: 'Approved' });
  show();
  fireEvent.change(await screen.findByLabelText('Decision note'), { target: { value: 'Late' } });
  fireEvent.click(screen.getByText('Reject'));
  fireEvent.click(screen.getByText('Confirm rejection'));
  expect(await screen.findByRole('alert')).toHaveTextContent('changed');
  fireEvent.click(screen.getByText('Refresh review'));
  expect(await screen.findByText('Approved')).toBeVisible();
  expect(api).toHaveBeenCalledTimes(3);
});
