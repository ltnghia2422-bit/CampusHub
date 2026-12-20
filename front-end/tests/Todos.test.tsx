import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import { currentAcademicYear } from '../src/todos/api';
import { SaveToTodoButton } from '../src/todos/SaveToTodoButton';
import { TodoPage } from '../src/todos/TodoPage';

type Item = {
  id: number;
  academicYear: string;
  semester: string;
  title: string;
  description: null;
  dueDate: string | null;
  isCompleted: boolean;
  relatedEventId: number | null;
  createdAt: string;
  updatedAt: string;
};
const item = (over: Partial<Item> = {}): Item => ({
  id: 1,
  academicYear: currentAcademicYear(),
  semester: '1',
  title: 'Read chapter 3',
  description: null,
  dueDate: null,
  isCompleted: false,
  relatedEventId: null,
  createdAt: '2030-01-10T09:00:00+07:00',
  updatedAt: '2030-01-10T09:00:00+07:00',
  ...over,
});
const json = (status: number, body?: unknown) =>
  new Response(body === undefined ? null : JSON.stringify(body), { status });

const fetchMock = vi.fn();
beforeEach(() => vi.stubGlobal('fetch', fetchMock));
afterEach(() => {
  fetchMock.mockReset();
  vi.unstubAllGlobals();
});

test('academic year starts in August', () => {
  expect(currentAcademicYear(new Date(2026, 7, 1))).toBe('2026-2027');
  expect(currentAcademicYear(new Date(2027, 2, 5))).toBe('2026-2027');
  expect(currentAcademicYear(new Date(2027, 6, 31))).toBe('2026-2027');
  expect(currentAcademicYear(new Date(2027, 7, 1))).toBe('2027-2028');
});

test('lists items for the selected year and sends the filter', async () => {
  fetchMock.mockResolvedValue(json(200, { items: [item()] }));
  render(<TodoPage />);
  expect(await screen.findByText('Read chapter 3')).toBeInTheDocument();
  const url = String(fetchMock.mock.calls[0][0]);
  expect(url).toBe(`/api/students/me/todos?academicYear=${currentAcademicYear()}`);
  fireEvent.change(screen.getByLabelText('Term'), { target: { value: '2' } });
  await waitFor(() => expect(String(fetchMock.mock.calls.at(-1)?.[0])).toContain('semester=2'));
});

test('shows an empty state and a clear message for accounts without MSSV', async () => {
  fetchMock.mockResolvedValue(json(200, { items: [] }));
  const view = render(<TodoPage />);
  expect(await screen.findByText(/No to-do items/)).toBeInTheDocument();
  view.unmount();
  fetchMock.mockResolvedValue(json(403, { error: { code: 'forbidden', message: 'x' } }));
  render(<TodoPage />);
  expect(await screen.findByRole('alert')).toHaveTextContent('assigned MSSV');
});

test('adds, completes and deletes an item', async () => {
  fetchMock.mockImplementation(async (_url: string, init?: RequestInit) => {
    if (init?.method === 'POST') return json(201, item({ id: 2, title: 'New' }));
    if (init?.method === 'PATCH') return json(200, item({ isCompleted: true }));
    if (init?.method === 'DELETE') return json(204);
    return json(200, { items: [item()] });
  });
  render(<TodoPage />);
  await screen.findByText('Read chapter 3');

  fireEvent.change(screen.getByLabelText('New to-do title'), { target: { value: 'New' } });
  fireEvent.click(screen.getByRole('button', { name: 'Add' }));
  await waitFor(() => {
    const post = fetchMock.mock.calls.find(([, init]) => init?.method === 'POST');
    expect(JSON.parse(post?.[1].body)).toEqual({
      academicYear: currentAcademicYear(),
      semester: '1',
      title: 'New',
      description: null,
      dueDate: null,
    });
  });

  fireEvent.click(screen.getByLabelText('Done: Read chapter 3'));
  await waitFor(() => {
    const patch = fetchMock.mock.calls.find(([, init]) => init?.method === 'PATCH');
    expect(patch?.[0]).toBe('/api/students/me/todos/1');
    expect(JSON.parse(patch?.[1].body)).toEqual({ isCompleted: true });
  });

  fireEvent.click(screen.getByLabelText('Delete: Read chapter 3'));
  await waitFor(() =>
    expect(fetchMock.mock.calls.some(([, init]) => init?.method === 'DELETE')).toBe(true),
  );
});

test('edits title, description, due date and term of an item', async () => {
  fetchMock.mockImplementation(async (_url: string, init?: RequestInit) =>
    init?.method === 'PATCH'
      ? json(200, item({ title: 'Renamed' }))
      : json(200, { items: [item()] }),
  );
  render(<TodoPage />);
  await screen.findByText('Read chapter 3');
  fireEvent.click(screen.getByRole('button', { name: 'Edit: Read chapter 3' }));
  fireEvent.change(screen.getByLabelText('Item title'), { target: { value: 'Renamed' } });
  fireEvent.change(screen.getByLabelText('Item description'), { target: { value: 'Pages 40-60' } });
  fireEvent.change(screen.getByLabelText('Item due date'), {
    target: { value: '2026-12-25T09:30' },
  });
  fireEvent.change(screen.getByLabelText('Item term'), { target: { value: '2' } });
  fireEvent.click(screen.getByRole('button', { name: 'Save' }));
  await waitFor(() => {
    const patch = fetchMock.mock.calls.find(([, init]) => init?.method === 'PATCH');
    expect(JSON.parse(patch?.[1].body)).toEqual({
      title: 'Renamed',
      description: 'Pages 40-60',
      dueDate: '2026-12-25T09:30:00+07:00',
      academicYear: currentAcademicYear(),
      semester: '2',
    });
  });
});

test('titles are rendered as plain text', async () => {
  fetchMock.mockResolvedValue(json(200, { items: [item({ title: '<b>bold</b>' })] }));
  render(<TodoPage />);
  const title = await screen.findByText('<b>bold</b>');
  expect(title.querySelector('b')).toBeNull();
});

test('validation errors show the first field message', async () => {
  fetchMock.mockResolvedValue(
    json(422, {
      error: {
        code: 'validation_error',
        message: 'Invalid request.',
        fields: [{ field: 'body.academicYear', message: 'Value error, Use the form YYYY-YYYY.' }],
      },
    }),
  );
  render(<TodoPage />);
  expect(await screen.findByRole('alert')).toHaveTextContent('Use the form YYYY-YYYY.');
});

test('save to to-do links the event and reports validation errors', async () => {
  fetchMock.mockResolvedValueOnce(
    json(422, { error: { code: 'validation_error', message: 'Invalid request.' } }),
  );
  render(<SaveToTodoButton eventId={9} eventTitle="Career fair" />);
  fireEvent.click(screen.getByRole('button', { name: 'Save to To-Do' }));
  fireEvent.click(screen.getByRole('button', { name: 'Add to list' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('Invalid request.');
  const body = JSON.parse(fetchMock.mock.calls[0][1].body);
  expect(body).toMatchObject({ title: 'Career fair', relatedEventId: 9, semester: '1' });

  fetchMock.mockResolvedValueOnce(json(201, item({ relatedEventId: 9 })));
  fireEvent.click(screen.getByRole('button', { name: 'Add to list' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Saved to your To-Do list.');
});
