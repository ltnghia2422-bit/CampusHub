import { Registrants } from './registrations/Registrants';
import { ReviewDetail } from './admin/ReviewDetail';
import { ReviewQueue } from './admin/ReviewQueue';
import { MyRegistrations } from './registrations/MyRegistrations';
import { Route, Routes } from 'react-router-dom';
import { AdminPage } from './admin/AdminPage';
import { RequireAdmin } from './auth/RequireAdmin';
import { Inbox } from './notifications/Inbox';
import { EmailPreferences } from './notifications/EmailPreferences';
import { Attendance } from './registrations/Attendance';
import { RegistrationResultPage } from './registrations/RegistrationResultPage';
import { LoginPage } from './auth/LoginPage';
import { RegisterPage } from './auth/RegisterPage';
import { OrganizerRequestPage } from './auth/OrganizerRequestPage';
import { EventEditor } from './events/EventEditor';
import { OrganizerEvents } from './events/OrganizerEvents';
import { Discovery } from './events/Discovery';
import { EventDetailPage } from './events/EventDetailPage';
import { Statistics } from './registrations/Statistics';
import { TodoPage } from './todos/TodoPage';

import { Home } from './ui/Campus';
export function App() {
  return (
    <Routes>
      <Route path="/organizer/events/:eventId/registrants" element={<Registrants />} />
      <Route
        path="/admin/reviews/:reviewId"
        element={
          <RequireAdmin>
            <ReviewDetail />
          </RequireAdmin>
        }
      />
      <Route
        path="/admin/reviews"
        element={
          <RequireAdmin>
            <ReviewQueue />
          </RequireAdmin>
        }
      />
      <Route path="/notifications" element={<Inbox />} />
      <Route path="/registrations" element={<MyRegistrations />} />
      <Route path="/organizer/stats" element={<Statistics />} />
      <Route path="/organizer/events/new" element={<EventEditor />} />
      <Route path="/organizer/events/:eventId/edit" element={<EventEditor />} />
      <Route path="/organizer/events" element={<OrganizerEvents />} />
      <Route path="/organizer/events/:eventId/stats" element={<Statistics />} />
      <Route path="/student/todos" element={<TodoPage />} />
      <Route
        path="/admin/accounts"
        element={
          <RequireAdmin>
            <AdminPage />
          </RequireAdmin>
        }
      />
      <Route
        path="/admin/notices"
        element={
          <RequireAdmin>
            <AdminPage initialTab="notices" />
          </RequireAdmin>
        }
      />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/organizer/request" element={<OrganizerRequestPage />} />
      <Route path="/events" element={<Discovery />} />
      <Route path="/events/:eventId" element={<EventDetailPage />} />
      <Route path="/events/:eventId/result" element={<RegistrationResultPage />} />
      <Route path="/" element={<Home />} />
      <Route path="/settings/notifications" element={<EmailPreferences />} />
      <Route path="/organizer/events/:eventId/attendance" element={<Attendance />} />
    </Routes>
  );
}
