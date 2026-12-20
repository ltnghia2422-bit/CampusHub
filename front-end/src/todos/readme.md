# todos (F09-A, optional extension)

Study Corner and the "Save to To-Do" button. Optional and outside the MVP: change request #180, issue #182.

- `TodoPage` is the page at `/student/todos` (route in `App.tsx`). It lists, creates, edits, completes and deletes items, filtered by academic year and term.
- `api.ts` wraps `/api/students/me/todos` with `apiFetch`, so the Bearer token, 401 handling and error shape come from `src/api/client.ts`.
- Dates are shown in `Asia/Ho_Chi_Minh`; `datetime-local` input is sent as UTC+7.

## Integrating `SaveToTodoButton` into SCR-04 (event detail)

```tsx
import { SaveToTodoButton } from '../todos/SaveToTodoButton';

{
  event.status === 'Published' && <SaveToTodoButton eventId={event.id} eventTitle={event.title} />;
}
```

- Props: `eventId` (number) and `eventTitle` (text, trimmed to 200 characters, used as the item title).
- Show it only for a signed-in user on a **Published** event. The backend is the authority: it answers 403 for an account without MSSV and 422 for an event that is not Published, and the button shows that message inline. Do not rely on hiding it.
- The button needs no state from SCR-04. On success it shows "Saved to your To-Do list." and does not navigate; link to `/student/todos` next to it if the design wants that.
- It creates one item per click. It does not detect an existing item for the same event (the API allows duplicates).
- It is mounted in `EventDetailPage` (SCR-04) for a signed-in user on a Published event, next to a link to `/student/todos`.
