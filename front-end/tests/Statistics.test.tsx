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
  expect(screen.getByText('Chưa có lượt đăng ký')).toBeInTheDocument();
  expect(screen.getByText('Chưa có dữ liệu điểm danh')).toBeInTheDocument();
});
test('pending does not reserve a seat', () => {
  render(
    <EventStatsCards
      data={{ ...empty, capacity: 3, registered: 1, pending: 1, remaining: 2, title: 'Workshop' }}
    />,
  );
  expect(screen.getByText(/Còn 2 chỗ/)).toBeInTheDocument();
  expect(screen.getByText(/Phân bổ 2 lượt/)).toBeInTheDocument();
});
