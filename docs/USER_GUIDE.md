# CampusHub user guide

How to use the website, by role. Setup instructions are in the [README](../README.md). Screenshots come from a local installation with demo data.

Paths such as `/events` are added to the site address, for example `http://localhost:5173/events`. All event times are Vietnam time (UTC+7).

## Contents

- [Roles](#roles)
- [Everyone: account and sign-in](#everyone-account-and-sign-in)
- [Finding events](#finding-events)
- [Registering for events](#registering-for-events)
- [Notifications and following](#notifications-and-following)
- [Study Corner](#study-corner)
- [Becoming an organizer](#becoming-an-organizer)
- [Organizer](#organizer)
- [Admin](#admin)
- [Features without a screen](#features-without-a-screen)
- [Coverage of use cases and screens](#coverage-of-use-cases-and-screens)

## Roles

| Role | How you get it |
| --- | --- |
| Visitor | Not signed in |
| User | Create an account |
| Student | An admin assigns a student ID (MSSV) to your account |
| Organizer | An admin approves your request or enables the permission |
| Admin | The first one is created by the seed script; admins can enable others |

One account can be Student, Organizer and Admin at the same time.

## Everyone: account and sign-in

### Create an account (`/register`)

1. Choose **Register** in the header.
2. Enter full name, email, password and password confirmation.
3. Choose **Create account**, then sign in.

The password needs 8 to 64 characters with at least one letter and one digit. Each email can be used once. A new account has no student ID and no extra permissions.

### Sign in and out (`/login`)

1. Choose **Sign in**, enter email and password.
2. To leave, choose **Log Out** in the header.

A session lasts at most 60 minutes. When it ends, the sign-in page says *Your session has ended* and returns you to the page you were on.

### Locked or disabled account

| Message | Meaning | What to do |
| --- | --- | --- |
| Too many failed attempts. Try again in 15 minutes. | Five wrong passwords in a row | Wait for the time shown. Admins cannot unlock it from the website |
| This account has been disabled. | An admin disabled it | Contact an administrator |

![Lockout message](images/lockout.png)

## Finding events

Home (`/`) lists upcoming events. **Discover events** (`/events`) adds search.

![Discover events](images/discover.png)

1. Type a keyword (matched literally against title and description), or set a start and end date.
2. Tick tags. An event must have **all** ticked tags.
3. Optionally tick **Only events with seats left** and choose a sort order.
4. Choose **Search**. **Clear filters** resets the page. Results show 10 events per page.

**Click an event title** to open its details: time, place, seats, registration deadline, tags and description. Visitors can read this; registering requires signing in.

![Event details](images/event-detail.png)

## Registering for events

### Register

1. Open the event and find the **Registration** panel.
2. Choose **Register**.

| Your account | Result |
| --- | --- |
| With a student ID | **Registered** immediately if a seat is free |
| Without a student ID | **Pending confirmation**. This does **not** hold a seat |

**Rules**

- Registration closes at the time shown on the event. By default that is 72 hours before the start; organizers can set 24 to 168 hours.
- A full event cannot be joined.
- Pending requests are decided from 72 hours before the event, oldest first. Those who get a seat become Registered; the rest are marked rejected because the event is full. You receive a notification either way.
- On a local installation there is no timer: pending requests are processed when the backend starts, when someone else requests a place inside the 72-hour window, or when the [release endpoint](../README.md#5-start-the-application) is called with `SCHEDULER_SECRET`.

### Cancel or withdraw

1. Open the event.
2. Choose **Cancel registration** (confirmed) or **Withdraw request** (pending).
3. Confirm with **Yes, cancel registration** or **Yes, withdraw request**.

A confirmed registration can be cancelled only **before the registration deadline**, and the seat is freed. A pending request can still be withdrawn after it.

### My registrations (`/registrations`)

Students only. Open it from **My registrations** under Quick links on the home page. It shows each event, its status and its history; **Manage registration** lets you cancel from there.

![My registrations](images/my-registrations.png)

Users without a student ID check a request on the event page instead.

## Notifications and following

### Inbox (`/notifications`)

Choose **Notifications** in the header. The badge shows unread items. Use **View event** to open the related event, or **Mark all as read**.

![Notifications](images/notifications.png)

You are notified about, among others: confirmed and cancelled registrations, a full-event rejection, changes to or cancellation of an event you joined, review decisions on your own events, messages from organizers and system notices.

### Follow an organizer (students)

On an event page choose **Follow organizer**; choose it again to unfollow. You are notified when that organizer publishes a new event.

### Email copies (`/settings/notifications`)

From the inbox choose **Email preferences** and switch **Receive email notifications**. Emails are sent only if the server has email configured, which is off by default.

## Study Corner

A personal to-do list for students, organized by academic year and term (`/student/todos`, **Study Corner** in the header).

1. Under **New task**, enter a title, choose the term, optionally a due date and details, then **Add**.
2. Filter by academic year and term; tick, **Edit** or **Delete** items.
3. From an event page, **Save to To-Do** then **Add to list** puts the event on your list.

![Study Corner](images/study-corner.png)

## Becoming an organizer

1. Sign in and choose **Request Organizer** (`/organizer/request`).
2. Optionally explain why, then **Submit request**. The status is **Pending**.
3. After an admin approves, sign in again or reload: **Manage events** appears in the header.

You can have one pending request at a time.

## Organizer

### Event life cycle

```mermaid
stateDiagram-v2
    [*] --> Draft: Create
    Draft --> PendingApproval: Submit for review
    Draft --> [*]: Delete draft
    PendingApproval --> Published: Admin approves
    PendingApproval --> Rejected: Admin rejects
    Rejected --> PendingApproval: Edit and resubmit
    Published --> Cancelled: Cancel event
```

### Create and submit

1. **Manage events** (`/organizer/events`) → **Create event**.
2. Step 1: title, location, description, optional banner URL, approved tags. Then **Next**.
3. Step 2: start, end, optional registration deadline and capacity. Then **Save draft**.
4. Back in Manage events, choose **Submit for review** and **Confirm**.

The deadline must be 24 to 168 hours before the start and still in the future when you submit. Leave it blank for 72 hours; in that case choose a start more than three days ahead.

Missing a tag? Open **Suggest a new tag**, enter a name and **Send suggestion**. It becomes available after an admin approves it.

![Manage events](images/manage-events.png)

### Edit, delete, cancel

| Action | Allowed when | Effect |
| --- | --- | --- |
| Edit event | Draft or Rejected | Saved directly |
| Edit event | Published, before the deadline | Sends a **revision** for approval; the current version stays public and the card shows *Revision pending* |
| Delete draft | Draft only | Removes it permanently |
| Cancel event | Published, at least 24 hours before the start | Requires a reason; participants are notified |

A revision cannot reduce capacity below the number already registered.

### Participants

Each published event offers three pages from Manage events.

**Registrants** (`/organizer/events/{id}/registrants`): totals, list, search by exact full name or MSSV, filter by status.

![Registrant list](images/registrants.png)

**Send a message** (on the Registrants or Attendance page):

1. Enter a subject (up to 120 characters) and message (up to 2000).
2. Choose **Review notice**, then **Confirm and send**.

It goes to everyone currently **Registered** and cannot be recalled.

**Attendance** (`/organizer/events/{id}/attendance`): search a participant and tick **Check in**. The page shows the attendance rate.

**Statistics** (`/organizer/events/{id}/stats`, or **Statistics** in the header for all your events): totals by status.

If an admin removes your organizer permission, your events stay visible, read-only, at `/organizer/events`.

## Admin

### Review events (`/admin/reviews`)

1. Choose **Reviews** and open a submission or revision.
2. Compare the content and history.
3. Write a **Decision note** (required), choose **Approve** or **Reject**, and confirm.

Approval publishes the event or applies the revision. The organizer is notified with your note.

![Approval queue](images/approval-queue.png)

### Accounts (`/admin/accounts`)

![Accounts](images/accounts.png)

1. Search by name, email or MSSV, or filter by status.
2. Choose **Edit** on an account.
3. To assign a student ID, choose **Find eligible MSSV** and **Use** one. Clear the field to revoke it.
4. Tick **Organizer** or **Admin**, or set **Status** to Disabled.
5. Enter a **Note** (required), **Review changes**, then **Confirm**.

An MSSV must be on the eligible list and belongs to one account. The last active admin cannot be removed or disabled. Every change is recorded.

### Organizer requests

In **Accounts**, open the **Organizer requests** tab, choose **Approve** or **Reject**, write a note and confirm.

### Tags

Open the **Tags** tab to add, rename or delete tags and to approve or reject suggestions (a note is required).

### System notices (`/admin/notices`)

Open the **Notices** tab, enter subject and message, **Review notice**, **Confirm and send**. It reaches all active accounts.

## Features without a screen

Event **feedback** and **questions and answers** exist in the backend only. Try them in Swagger UI (`http://127.0.0.1:8000/docs`):

| Endpoint | Who |
| --- | --- |
| `POST /api/events/{event_id}/feedbacks` | A participant marked as attended, after the event ends |
| `GET /api/events/{event_id}/feedbacks` | Read ratings and comments |
| `POST /api/events/{event_id}/inquiries` | Ask a question about a published event |
| `PATCH /api/inquiries/{inquiry_id}/answer` | The event organizer answers |

## Coverage of use cases and screens

"Walked through" means the steps were performed in the browser on a clean local installation on 22 December 2026 (application code of commit `51b855d`). It is a documentation check, **not** PA4 acceptance testing.

| Use case | Where | Walked through |
| --- | --- | :-: |
| UC-01 Register account | `/register` | Yes |
| UC-02 Log in | `/login` | Yes |
| UC-03 MSSV and organizer permissions | `/organizer/request`, `/admin/accounts` | Yes |
| UC-04 Browse, search, filter | `/events` | Yes (keyword) |
| UC-05 View event details | `/events/{id}` | Yes |
| UC-06 Create event | `/organizer/events/new` | Yes |
| UC-07 Edit event | `/organizer/events/{id}/edit` | Yes (published revision) |
| UC-08 Submit for approval | `/organizer/events` | Yes |
| UC-09 Cancel event | `/organizer/events` | Yes |
| UC-10 Register for event | `/events/{id}` | Yes (with and without MSSV) |
| UC-11 Cancel registration | `/events/{id}`, `/registrations` | Yes (event page) |
| UC-12 Registrant list | `/organizer/events/{id}/registrants` | Yes |
| UC-13 My registrations | `/registrations` | Yes |
| UC-14 View notifications | `/notifications` | Yes |
| UC-15 Message participants | registrant and attendance pages | Yes |
| UC-16 Admin notice | `/admin/notices` | Yes |
| UC-17 Automatic notification | inbox | Yes (registration notices); release of pending requests not exercised |
| UC-18 Review and decide | `/admin/reviews` | Yes (approve and reject) |
| UC-19 View accounts | `/admin/accounts` | Yes |
| UC-20 Log out | header | Yes |
| UC-21 Delete draft | `/organizer/events` | Yes |
| UC-22 My events | `/organizer/events` | Yes |
| UC-23 Follow organizer | `/events/{id}` | Yes (follow) |

| Screen | Name | Route |
| --- | --- | --- |
| SCR-01 | Login | `/login` |
| SCR-02 | User registration | `/register` |
| SCR-03 | Event discovery | `/events` |
| SCR-04 | Event details | `/events/{id}` |
| SCR-05 | Registration confirmation | `/events/{id}/result` |
| SCR-06 | My registrations | `/registrations` |
| SCR-07 | Notifications | `/notifications` |
| SCR-08 | Organizer dashboard | `/organizer/events` |
| SCR-09 | Create or edit event | `/organizer/events/new`, `/organizer/events/{id}/edit` |
| SCR-10 | Registrant list | `/organizer/events/{id}/registrants` |
| SCR-11 | Approval queue | `/admin/reviews` |
| SCR-12 | Event review | `/admin/reviews/{id}` |
| SCR-13 | Account management | `/admin/accounts` |
| SCR-14 | Admin notice | `/admin/notices` |
