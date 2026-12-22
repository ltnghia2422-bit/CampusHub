import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import { test, expect, vi } from 'vitest';
import { EventEditor } from '../src/events/EventEditor';
import { apiFetch } from '../src/api/client';
vi.mock('../src/auth/useAuth', () => ({ useAuth: () => ({ user: { id: 1, canOrganize: true } }) }));
vi.mock('../src/api/client', () => ({ apiFetch: vi.fn(), ApiError: class extends Error {} }));
const api = vi.mocked(apiFetch);
const draft = {
  id: 1,
  title: 'Campus day',
  description: 'Hands-on workshop',
  location: 'Hall B',
  image_url: null,
  tags: [{ id: 7, name: 'Workshop' }],
  version: 6,
  capacity: 20,
  registered_count: 0,
  status: 'Draft',
  starts_at: '2099-01-08T07:00:00Z',
  ends_at: '2099-01-08T10:00:00Z',
  cutoff_at: '2099-01-06T07:00:00Z',
};
async function show(status = 'Draft') {
  api
    .mockReset()
    .mockResolvedValueOnce([])
    .mockResolvedValueOnce({ ...draft, status });
  render(
    <MemoryRouter initialEntries={['/1']}>
      <Routes>
        <Route path="/:eventId" element={<EventEditor />} />
      </Routes>
    </MemoryRouter>,
  );
  await screen.findByText('Next');
}
test('keeps the original version, approved tags and Vietnam time when editing', async () => {
  await show();
  expect(screen.getByLabelText('Workshop')).toBeChecked();
  fireEvent.click(screen.getByText('Next'));
  expect(screen.getByLabelText('Start')).toHaveValue('2099-01-08T14:00');
  api.mockResolvedValueOnce({ outcome: 'updated' });
  fireEvent.click(screen.getByText('Save changes'));
  expect(await screen.findByText('Changes saved.')).toBeVisible();
  expect(api).toHaveBeenLastCalledWith('/api/organizer/events/1', {
    method: 'PUT',
    json: expect.objectContaining({
      expected_version: 6,
      tag_ids: [7],
      description: draft.description,
    }),
  });
});
test('blocks an invalid registration window without sending a write', async () => {
  await show();
  fireEvent.click(screen.getByText('Next'));
  fireEvent.change(screen.getByLabelText('Registration closes'), {
    target: { value: '2099-01-08T12:00' },
  });
  fireEvent.click(screen.getByText('Save changes'));
  expect(screen.getByRole('alert')).toHaveTextContent('24 to 168');
  expect(api).toHaveBeenCalledTimes(2);
});
test('asks for confirmation before sending a revision for a published event', async () => {
  await show('Published');
  fireEvent.click(screen.getByText('Next'));
  fireEvent.click(screen.getByText('Review revision'));
  expect(screen.getByText('Confirm revision')).toBeVisible();
  expect(api).toHaveBeenCalledTimes(2);
});
test('a tag proposal does not submit or replace the draft', async () => {
  await show();
  fireEvent.click(screen.getByText('Suggest a new tag'));
  fireEvent.change(screen.getByLabelText('Tag name'), { target: { value: ' Art ' } });
  api.mockResolvedValueOnce({});
  fireEvent.click(screen.getByText('Send suggestion'));
  expect(await screen.findByText(/Tag proposed/)).toBeVisible();
  expect(api).toHaveBeenLastCalledWith('/api/organizer/tag-requests', {
    method: 'POST',
    json: { proposed_name: 'Art' },
  });
  expect(screen.getByLabelText('Event title')).toHaveValue('Campus day');
});

test.each(['Event title', 'Location', 'Description'])(
  'TC-57 identifies a blank %s and allows correction',
  async (label) => {
    await show();
    const field = screen.getByLabelText(label);
    fireEvent.change(field, { target: { value: '   ' } });
    fireEvent.click(screen.getByText('Next'));
    expect(field).toHaveFocus();
    expect(field).toHaveAccessibleDescription(label + ' is required.');
    expect(field).toHaveAttribute('aria-invalid', 'true');
    expect(api).toHaveBeenCalledTimes(2);
    fireEvent.change(field, { target: { value: 'Corrected' } });
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    fireEvent.click(screen.getByText('Next'));
    expect(screen.getByText('Save changes')).toBeVisible();
  },
);

test('TC-57 names the first empty required input inside the details fieldset', async () => {
  await show();
  const field = screen.getByLabelText('Event title');
  fireEvent.change(field, { target: { value: '' } });
  fireEvent.click(screen.getByText('Next'));
  expect(field).toHaveAccessibleDescription('Event title is required.');
  expect(api).toHaveBeenCalledTimes(2);
});
