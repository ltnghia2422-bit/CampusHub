import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';

import { TagsTab } from '../src/admin/TagsTab';

const tag = (id: number, name: string) => ({ id, name, created_at: '2030-01-01T00:00:00Z' });
const proposal = (id: number, name: string) => ({
  id,
  proposer_id: 5,
  proposed_name: name,
  status: 'Pending',
  submitted_at: '2030-01-01T00:00:00Z',
  decision_note: null,
});

function reply(status: number, body: unknown) {
  return new Response(status === 204 ? null : JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

// Serves the two lists; `write` answers any POST/PUT/DELETE.
function server(write: (path: string, init: RequestInit) => Response = () => reply(200, {})) {
  const request = vi.fn().mockImplementation((path: string, init?: RequestInit) => {
    if (init?.method && init.method !== 'GET') return Promise.resolve(write(path, init));
    if (path.startsWith('/api/tags'))
      return Promise.resolve(reply(200, [tag(1, 'Career'), tag(2, 'Music')]));
    return Promise.resolve(reply(200, [proposal(9, 'Robotics')]));
  });
  vi.stubGlobal('fetch', request);
  return request;
}

const writes = (request: ReturnType<typeof vi.fn>) =>
  request.mock.calls.filter(([, init]) => init?.method && init.method !== 'GET');

afterEach(() => vi.unstubAllGlobals());

test('lists approved tags and pending proposals', async () => {
  const request = server();
  render(<TagsTab />);
  expect(await screen.findByText('Career')).toBeInTheDocument();
  expect(screen.getByText('Music')).toBeInTheDocument();
  expect(screen.getByText('Robotics')).toBeInTheDocument();
  const paths = request.mock.calls.map(([path]) => String(path));
  expect(paths).toContain('/api/tags?sort_by=name_asc');
  expect(paths).toContain('/api/admin/tag-requests?status=Pending');
});

test('adds a tag and reloads the lists', async () => {
  const request = server();
  render(<TagsTab />);
  await screen.findByText('Career');
  fireEvent.change(screen.getByLabelText('New tag name'), { target: { value: '  Sports ' } });
  fireEvent.click(screen.getByRole('button', { name: 'Add tag' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Tag created.');
  const [post] = writes(request);
  expect(post[0]).toBe('/api/admin/tags');
  expect(JSON.parse(post[1].body)).toEqual({ name: 'Sports' });
  expect(request.mock.calls.filter(([p]) => String(p).startsWith('/api/tags'))).toHaveLength(2);
});

test('a blank tag name is not sent', async () => {
  const request = server();
  render(<TagsTab />);
  await screen.findByText('Career');
  fireEvent.click(screen.getByRole('button', { name: 'Add tag' }));
  expect(screen.getByRole('alert')).toHaveTextContent('Enter a tag name.');
  expect(writes(request)).toHaveLength(0);
});

test('renames a tag', async () => {
  const request = server();
  render(<TagsTab />);
  fireEvent.click(await screen.findByRole('button', { name: 'Rename Career' }));
  fireEvent.change(screen.getByLabelText('New name for Career'), { target: { value: 'Jobs' } });
  fireEvent.click(screen.getByRole('button', { name: 'Save name' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Tag renamed.');
  const [put] = writes(request);
  expect(put[0]).toBe('/api/admin/tags/1');
  expect(put[1].method).toBe('PUT');
  expect(JSON.parse(put[1].body)).toEqual({ name: 'Jobs' });
});

test('deleting a tag asks first and shows the API conflict message', async () => {
  const request = server(() =>
    reply(409, { error: { code: 'tag_in_use', message: 'The tag is still used.' } }),
  );
  render(<TagsTab />);
  fireEvent.click(await screen.findByRole('button', { name: 'Delete Music' }));
  expect(writes(request)).toHaveLength(0);
  fireEvent.click(screen.getByRole('button', { name: 'Yes, delete tag' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('The tag is still used.');
  const [del] = writes(request);
  expect(del[0]).toBe('/api/admin/tags/2');
  expect(del[1].method).toBe('DELETE');
});

test('approving a proposal needs a note', async () => {
  const request = server();
  render(<TagsTab />);
  fireEvent.click(await screen.findByRole('button', { name: 'Approve Robotics' }));
  fireEvent.click(screen.getByRole('button', { name: 'Confirm approval' }));
  expect(screen.getByRole('alert')).toHaveTextContent('Enter a note explaining the decision.');
  expect(writes(request)).toHaveLength(0);
  fireEvent.change(screen.getByLabelText('Note (required)'), { target: { value: 'Fits.' } });
  fireEvent.click(screen.getByRole('button', { name: 'Confirm approval' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Proposal approved.');
  const [post] = writes(request);
  expect(post[0]).toBe('/api/admin/tag-requests/9/decision');
  expect(JSON.parse(post[1].body)).toEqual({ approve: true, decision_note: 'Fits.' });
});

test('shows a message when the lists cannot be loaded', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue(reply(500, { error: { code: 'x', message: 'x' } })),
  );
  render(<TagsTab />);
  expect(await screen.findByRole('alert')).toHaveTextContent('Could not load the tags.');
});
