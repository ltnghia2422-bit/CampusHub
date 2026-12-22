import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';

import { NoticesTab } from '../src/admin/NoticesTab';
import { NoticeForm } from '../src/notifications/NoticeForm';

function reply(status: number, body: unknown) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

afterEach(() => vi.unstubAllGlobals());

function fill(subject: string, body: string) {
  fireEvent.change(screen.getByLabelText('Subject'), { target: { value: subject } });
  fireEvent.change(screen.getByLabelText('Message'), { target: { value: body } });
}

test('an empty subject or message is not sent', () => {
  const request = vi.fn();
  vi.stubGlobal('fetch', request);
  render(<NoticesTab />);
  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));
  expect(screen.getByRole('alert')).toHaveTextContent('Enter a subject.');
  fill('Maintenance', '   ');
  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));
  expect(screen.getByRole('alert')).toHaveTextContent('Enter a message.');
  expect(request).not.toHaveBeenCalled();
});

test('the admin reviews, confirms and sees the number of recipients', async () => {
  const request = vi.fn().mockResolvedValue(reply(200, { recipientCount: 42 }));
  vi.stubGlobal('fetch', request);
  render(<NoticesTab />);
  fill('  Maintenance  ', ' Tonight at 22:00. ');
  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));
  expect(screen.getByText(/all active accounts/)).toBeInTheDocument();
  expect(request).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'Confirm and send' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Notice sent to 42 recipients.');
  const [path, init] = request.mock.calls[0];
  expect(path).toBe('/api/notifications/broadcast');
  expect(init.method).toBe('POST');
  expect(JSON.parse(init.body)).toEqual({ subject: 'Maintenance', body: 'Tonight at 22:00.' });
  expect(new Headers(init.headers).get('Idempotency-Key')).toBeTruthy();
  expect(screen.getByLabelText('Subject')).toHaveValue('');
});

test('Back returns to the form without sending', () => {
  const request = vi.fn();
  vi.stubGlobal('fetch', request);
  render(<NoticesTab />);
  fill('Hello', 'World');
  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));
  fireEvent.click(screen.getByRole('button', { name: 'Back' }));
  expect(screen.getByLabelText('Subject')).toHaveValue('Hello');
  expect(request).not.toHaveBeenCalled();
});

test('a retry after a lost answer reuses the key; editing makes a new one', async () => {
  const request = vi
    .fn()
    .mockRejectedValueOnce(new TypeError('network'))
    .mockResolvedValueOnce(reply(200, { recipientCount: 3 }));
  vi.stubGlobal('fetch', request);
  render(<NoticesTab />);
  fill('Hello', 'World');
  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));
  fireEvent.click(screen.getByRole('button', { name: 'Confirm and send' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('Send it again');
  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));
  fireEvent.click(screen.getByRole('button', { name: 'Confirm and send' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Notice sent to 3 recipients.');
  const keys = request.mock.calls.map(([, init]) =>
    new Headers(init.headers).get('Idempotency-Key'),
  );
  expect(keys[0]).toBe(keys[1]);
});

test('an API conflict is shown with its own message', async () => {
  vi.stubGlobal(
    'fetch',
    vi
      .fn()
      .mockResolvedValue(reply(409, { error: { code: 'x', message: 'The event is closed.' } })),
  );
  render(
    <NoticeForm
      endpoint="/api/notifications/events/7/send"
      heading="Message participants"
      audience="everyone"
    />,
  );
  fill('Hello', 'World');
  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));
  fireEvent.click(screen.getByRole('button', { name: 'Confirm and send' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('The event is closed.');
});

test('an organizer notice goes to the event endpoint and counts one recipient', async () => {
  const request = vi.fn().mockResolvedValue(reply(200, { recipientCount: 1 }));
  vi.stubGlobal('fetch', request);
  render(
    <NoticeForm
      endpoint="/api/notifications/events/7/send"
      heading="Message participants"
      audience="everyone"
    />,
  );
  fill('Hello', 'World');
  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));
  fireEvent.click(screen.getByRole('button', { name: 'Confirm and send' }));
  expect(await screen.findByRole('status')).toHaveTextContent('Notice sent to 1 recipient.');
  expect(request.mock.calls[0][0]).toBe('/api/notifications/events/7/send');
});

test('editing a notice after a failed request creates a new idempotency key', async () => {
  const request = vi
    .fn()
    .mockRejectedValueOnce(new TypeError('network'))
    .mockResolvedValueOnce(reply(200, { recipientCount: 3 }));

  vi.stubGlobal('fetch', request);
  render(<NoticesTab />);

  fill('Hello', 'World');
  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));
  fireEvent.click(screen.getByRole('button', { name: 'Confirm and send' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('Send it again');

  // The form is shown again after the failed request.
  fireEvent.change(screen.getByLabelText('Message'), {
    target: { value: 'Updated message' },
  });

  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));
  fireEvent.click(screen.getByRole('button', { name: 'Confirm and send' }));

  expect(await screen.findByRole('status')).toHaveTextContent('Notice sent to 3 recipients.');

  const keys = request.mock.calls.map(([, init]) =>
    new Headers(init.headers).get('Idempotency-Key'),
  );

  expect(keys[0]).not.toBe(keys[1]);
});

test('does not report success when an event has no recipients', async () => {
  const request = vi.fn().mockResolvedValue(reply(200, { recipientCount: 0 }));
  vi.stubGlobal('fetch', request);

  render(
    <NoticeForm
      endpoint="/api/notifications/events/7/send"
      heading="Message participants"
      audience="everyone currently registered"
    />,
  );

  fill('Hello', 'World');
  fireEvent.click(screen.getByRole('button', { name: 'Review notice' }));

  expect(request).not.toHaveBeenCalled();

  fireEvent.click(screen.getByRole('button', { name: 'Confirm and send' }));

  expect(await screen.findByRole('status')).toHaveTextContent(
    'There are no recipients. The notice was not sent.',
  );
  expect(screen.getByLabelText('Subject')).toHaveValue('Hello');
  expect(screen.getByLabelText('Message')).toHaveValue('World');
});
