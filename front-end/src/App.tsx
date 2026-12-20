import { Attendance } from './registrations/Attendance';
import { Route, Routes } from 'react-router-dom';

import { Statistics } from './registrations/Statistics';
import { TodoPage } from './todos/TodoPage';

function HomePlaceholder() {
  return (
    <main className="p-6">
      <h1 className="text-2xl font-semibold">CampusHub</h1>
    </main>
  );
}

export function App() {
  return (
    <Routes>
      <Route path="/organizer/stats" element={<Statistics />} />
      <Route path="/organizer/events/:eventId/stats" element={<Statistics />} />
      <Route path="/student/todos" element={<TodoPage />} />
      <Route path="/" element={<HomePlaceholder />} />
      <Route path="/organizer/events/:eventId/attendance" element={<Attendance />} />
    </Routes>
  );
}
