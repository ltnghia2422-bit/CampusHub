import { render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import { EventStatsCards } from '../src/registrations/Statistics';
const empty = {
  capacity: 0,
  remaining: 0,
  registered: 0,
  pending: 0,
  cancelled: 0,
  rejectedFull: 0,
};
test('empty organizer and attendance unavailable', () => {
  render(<EventStatsCards data={{ ...empty, events: { Published: 0 } }} />);
  expect(screen.getByText('No registrations yet')).toBeInTheDocument();
  expect(screen.getByText('No attendance data yet')).toBeInTheDocument();
});
test('pending does not reserve a seat', () => {
  render(
    <EventStatsCards
      data={{ ...empty, capacity: 3, registered: 1, pending: 1, remaining: 2, title: 'Workshop' }}
    />,
  );
  expect(screen.getByText(/Available: 2/)).toBeInTheDocument();
  expect(screen.getByText('Registrations by status (2)')).toBeInTheDocument();
});

test('organizer-provided event titles render as plain text', () => {
  const title = '<b>Student fair</b>';
  render(<EventStatsCards data={{ ...empty, title }} />);
  const heading = screen.getByRole('heading', { name: title });
  expect(heading).toHaveTextContent(title);
  expect(heading.querySelector('b')).toBeNull();
});
