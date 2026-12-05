# Hợp đồng API CampusHub (CH-011)

**Trạng thái:** đề xuất, chờ Team Lead duyệt và người làm frontend xác nhận.
**Bản chất:** phụ lục thiết kế mới. PA3 chưa có danh sách endpoint; nội dung này phải vào mục *Deviations* của PA5.
**Nguồn:** PA2 (FR-01…54 trừ FR-44, BR, UC-01…23) > PA3 (CMP-01…07, thao tác §4.3). Mâu thuẫn thì PA2 thắng.

## 1. Quy ước chung

- JSON, UTF-8, tên trường `camelCase` (theo value object của PA3). Id là số nguyên.
- Thời điểm: ISO 8601 có offset, ví dụ `2026-06-01T16:00:00+07:00`. Giao diện hiển thị theo `Asia/Ho_Chi_Minh`.
- Xác thực: header `Authorization: Bearer <JWT>`; JWT sống tối đa 60 phút (FR-03).
- Server kiểm tra lại trạng thái tài khoản, quyền, MSSV, quyền sở hữu ở **mọi** request (FR-06, ADR-003). Cờ quyền trả cho giao diện chỉ để ẩn/hiện.
- Trường lạ trong body bị từ chối (422), để không ai tự gửi `mssv`, `isAdmin`, `ownerId` (FR-02).

### 1.1 Ký hiệu quyền

| Ký hiệu | Nghĩa |
|---|---|
| Public | Không cần đăng nhập |
| User | Tài khoản Active đã đăng nhập |
| Student | User có MSSV do Admin gán |
| Organizer | User có quyền Organizer |
| Owner | Organizer **hiện còn quyền** và sở hữu sự kiện |
| Admin | User có quyền Admin |

### 1.2 Phân trang

Mọi danh sách có `?page=` (từ 1, mặc định 1), cố định 10 phần tử, client không đổi được cỡ trang.

```ts
Page<T> = { items: T[]; page: number; pageSize: 10; total: number }
```

Trang vượt quá cuối trả `items: []`. Ngoại lệ không phân trang: danh sách tag và danh sách Organizer.

### 1.3 Lỗi

Định dạng của CH-006:

```ts
{ error: { code: string; message: string; fields?: { field: string; message: string }[] } }
```

Mã dùng chung, không lặp lại ở từng endpoint:

| HTTP | code | Khi nào |
|---|---|---|
| 401 | `unauthorized` | Thiếu, sai, hết hạn hoặc đã thu hồi token; tài khoản bị vô hiệu |
| 403 | `forbidden` | Đã đăng nhập nhưng thiếu quyền (Student, Organizer, Admin) |
| 404 | `not_found` | Không tồn tại, **hoặc** là tài nguyên riêng của người khác (không để lộ là có) |
| 422 | `validation_error` | Body/query sai kiểu hoặc sai quy tắc trường; kèm `fields` |
| 500 | `internal_error` | Lỗi không dự kiến |

Lỗi nghiệp vụ dùng 409 với `code` riêng, trừ khi bảng ghi khác.

## 2. Kiểu dữ liệu dùng chung

```ts
AccountStatus = "Active" | "Disabled"
EventStatus = "Draft" | "PendingApproval" | "Rejected" | "Published" | "Cancelled"
ParticipationStatus = "PendingConfirmation" | "Registered" | "RejectedFull"
                    | "CancelledByUser" | "CancelledByOrganizer"
ReviewStatus = "PendingReview" | "InReview" | "Approved" | "Rejected"
ReviewKind = "InitialSubmission" | "PublishedRevision"
RequestStatus = "Pending" | "Approved" | "Rejected"
NoticeKind = "N1"|"N2"|"N3"|"N4"|"N5"|"N6"|"N7"|"N8"|"N9"|"PendingFullFailure"

Me = { id; email; fullName; status: AccountStatus; mssv: string | null;
       isOrganizer: boolean; isAdmin: boolean }
AccountView = Me                       // không bao giờ có mật khẩu băm hay token
PersonRef = { id; fullName }
Tag = { id; name }

EventData = { title; description; location; startAt; endAt; capacity: number;
              cutoffAt?: string; imageUrl?: string | null; approvedTagIds: number[] }
// cutoffAt bỏ trống thì server đặt startAt − 72h

EventSummary = { id; title; imageUrl: string | null; organizer: PersonRef; location;
                 startAt; endAt; tags: Tag[]; capacity; remainingSeats; cutoffAt;
                 registrationOpen: boolean }

Participation = { eventId; cycle: number; status: ParticipationStatus;
                  requestedAt; changedAt; canCancel: boolean }

EventDetail = EventSummary & { description; status: EventStatus;
                cancellationReason?: string; cancelledAt?: string;
                myParticipation: Participation | null; canRegister: boolean }

ReviewSummary = { id; kind: ReviewKind; status: ReviewStatus; version; submittedAt;
                  decisionNote?: string; decidedAt?: string; invalidatedAt?: string }

ManagedEvent = EventData & { id; status: EventStatus; version; tags: Tag[];
                registeredCount; latestReview: ReviewSummary | null;
                cancellationReason?: string; cancelledAt?: string; readOnly: boolean }
```

`readOnly` đúng khi người xem đã mất quyền Organizer (FR-21).

## 3. Module `auth` (CMP-02)

### 3.1 Tài khoản và phiên

| # | Method, đường dẫn | Quyền | Request → Response | Lỗi riêng | UC / FR / SCR |
|---|---|---|---|---|---|
| A1 | `POST /api/auth/register` | Public | `{ email, fullName, password }` → 201 `Me` | `email_taken` | UC-01 / FR-01, 02 / SCR-02 |
| A2 | `POST /api/auth/login` | Public | `{ email, password }` → `{ accessToken, expiresAt, user: Me }` | 401 `invalid_credentials`, 401 `account_disabled` | UC-02 / FR-03, 04 / SCR-01 |
| A3 | `POST /api/auth/logout` | User | — → 204 | | UC-20 / FR-05 / mọi màn hình |
| A4 | `GET /api/auth/me` | User | → `Me` | | UC-02 / FR-03, 06 / mọi màn hình |

Mật khẩu 8–64 ký tự, có ít nhất một chữ và một số. Email được chuẩn hóa (chữ thường, bỏ khoảng trắng đầu/cuối) trước khi so.

### 3.2 Yêu cầu quyền Organizer

```ts
OrganizerRequest = { id; status: RequestStatus; submittedAt; decisionNote?: string; decidedAt?: string }
OrganizerRequestAdmin = OrganizerRequest & { applicant: AccountView; decidedBy?: PersonRef }
```

| # | Method, đường dẫn | Quyền | Request → Response | Lỗi riêng | UC / FR / SCR |
|---|---|---|---|---|---|
| A5 | `POST /api/auth/organizer-requests` | User | `{ note }` → 201 `OrganizerRequest`; đang có Pending thì 200 trả chính nó | `already_organizer` | UC-03 / FR-07 / xem §9 |
| A6 | `GET /api/auth/organizer-requests/mine` | User | → `Page<OrganizerRequest>` | | UC-03 / FR-07, BR-14 |
| A7 | `GET /api/auth/organizer-requests?status=` | Admin | → `Page<OrganizerRequestAdmin>` | | UC-03, 19 / FR-07, 50, 51 / SCR-13 |
| A8 | `POST /api/auth/organizer-requests/{id}/decision` | Admin | `{ approve: boolean, note }` → `OrganizerRequestAdmin` | `already_decided` | UC-03 / FR-07 / SCR-13 |

### 3.3 Quản lý tài khoản

| # | Method, đường dẫn | Quyền | Request → Response | Lỗi riêng | UC / FR / SCR |
|---|---|---|---|---|---|
| A9 | `GET /api/auth/accounts?q=&status=&capability=` | Admin | `capability`: `student\|organizer\|admin`; `q` khớp tên, email, MSSV → `Page<AccountView>` | | UC-19 / FR-50, 51 / SCR-13 |
| A10 | `GET /api/auth/eligible-students?q=` | Admin | chỉ MSSV chưa gán → `Page<{ mssv, schoolEmail }>` | | UC-03 / FR-02, 08 / SCR-13 |
| A11 | `PATCH /api/auth/accounts/{id}` | Admin | `{ mssv?: string\|null, isOrganizer?: boolean, isAdmin?: boolean, note }` → `AccountView` | `mssv_not_eligible`, `mssv_taken`, `last_admin` | UC-03 / FR-02, 07, 08 / SCR-13 |

Trong A11, trường vắng mặt nghĩa là giữ nguyên; `mssv: null` là thu hồi. Thu hồi Organizer giữ nguyên sự kiện và lịch sử.

## 4. Module `events` (CMP-03)

### 4.1 Khám phá và chi tiết

| # | Method, đường dẫn | Quyền | Request → Response | Lỗi riêng | UC / FR / SCR |
|---|---|---|---|---|---|
| E1 | `GET /api/events` | Public | `q, tagIds (lặp), startFrom, startTo (YYYY-MM-DD, giờ VN, tính cả hai đầu), organizerId, available=true` → `Page<EventSummary>` | | UC-04 / FR-09–11, 13, 52 / SCR-03 |
| E2 | `GET /api/events/{id}` | Public, token tùy chọn | → `EventDetail` | | UC-05 / FR-12–14, 28 / SCR-04 |
| E3 | `GET /api/events/tags` | Public | → `Tag[]` (chỉ tag đã duyệt) | | UC-04 / FR-52 / SCR-03, 09 |
| E4 | `GET /api/events/organizers` | Public | → `PersonRef[]` có sự kiện Published | | UC-04 / FR-11 / SCR-03 |

E1: các bộ lọc kết hợp AND; thứ tự `startAt` rồi `id`; chỉ sự kiện Published. `q` không phân biệt hoa thường, khớp **tiêu đề hoặc mô tả** (xem §9).
E2: sự kiện không Published trả 404, trừ người có quyền theo BR-04/BR-14 (Student/người tham gia còn giữ bản ghi của sự kiện Cancelled, Owner, Admin).

### 4.2 Sự kiện của Organizer

| # | Method, đường dẫn | Quyền | Request → Response | Lỗi riêng | UC / FR / SCR |
|---|---|---|---|---|---|
| E5 | `GET /api/events/mine?status=` | User từng sở hữu sự kiện hoặc Organizer | → `Page<ManagedEvent>` | | UC-22 / FR-21–23 / SCR-08 |
| E6 | `GET /api/events/mine/{id}` | Chủ sự kiện | → `ManagedEvent & { openRevision: (ReviewSummary & { proposed: EventData }) \| null; reviews: ReviewSummary[] }` | | UC-07, 22 / FR-17, 22 / SCR-08, 09 |
| E7 | `POST /api/events` | Organizer | `EventData` → 201 `ManagedEvent` (Draft) | `tag_not_approved` | UC-06 / FR-15, 16 / SCR-09 |
| E8 | `PUT /api/events/{id}` | Owner | `EventData & { expectedVersion }` → `{ outcome: "Saved"\|"RevisionSubmitted"\|"Unchanged", event: ManagedEvent }` | `stale_version`, `event_not_editable`, `revision_already_open`, `cutoff_passed`, `capacity_below_registered`, `tag_not_approved` | UC-07 / FR-16, 17, 22 / SCR-09 |
| E9 | `POST /api/events/{id}/submit` | Owner | `{ expectedVersion }` → `ReviewSummary` | `stale_version`, `event_not_submittable`, `cutoff_passed` | UC-08 / FR-18, 22 / SCR-08, 09 |
| E10 | `POST /api/events/{id}/cancel` | Owner | `{ reason }` → `ManagedEvent` | `event_not_published`, `cancel_window_closed` (t > S − 24h) | UC-09 / FR-19 / SCR-08 |
| E11 | `DELETE /api/events/{id}` | Owner | → 204 | `event_not_draft` | UC-21 / FR-20, 23 / SCR-08 |

E8: Draft/Rejected được lưu trực tiếp (`Saved`); Published tạo revision riêng, trường công khai giữ nguyên (`RevisionSubmitted`); không đổi gì thì `Unchanged`. `Pending Approval` và `Cancelled` không sửa được.
Lỗi trường (thiếu, thời gian bắt đầu không ở tương lai, kết thúc trước bắt đầu, sức chứa ≤ 0, cutoff ngoài 24–168 giờ) trả 422.

### 4.3 Đề xuất tag

```ts
TagRequest = { id; name; status: RequestStatus; submittedAt; proposer: PersonRef;
               decisionNote?: string; decidedAt?: string; approvedTagId?: number }
```

| # | Method, đường dẫn | Quyền | Request → Response | Lỗi riêng | UC / FR / SCR |
|---|---|---|---|---|---|
| E12 | `POST /api/events/tag-requests` | Organizer | `{ name }` → 201 `TagRequest`; đã có Pending cùng tên thì 200 trả chính nó | `tag_exists` | UC-06 / FR-52 / SCR-09 |
| E13 | `GET /api/events/tag-requests/mine` | Organizer | → `Page<TagRequest>` | | UC-06 / FR-52, BR-14 / SCR-09 |
| E14 | `GET /api/events/tag-requests?status=` | Admin | → `Page<TagRequest>` | | UC-03 / FR-51, 52 / xem §9 |
| E15 | `POST /api/events/tag-requests/{id}/decision` | Admin | `{ approve, note }` → `TagRequest` | `already_decided`, `tag_exists` | UC-03 / FR-52 / xem §9 |

### 4.4 Duyệt sự kiện

```ts
ReviewQueueItem = ReviewSummary & { eventId; title; owner: PersonRef }
ReviewDetail = ReviewQueueItem & { baseEventVersion; current: ManagedEvent;
               proposed: EventData & { tags: Tag[] };
               history: (ReviewSummary & { reviewer?: PersonRef })[] }
```

| # | Method, đường dẫn | Quyền | Request → Response | Lỗi riêng | UC / FR / SCR |
|---|---|---|---|---|---|
| E16 | `GET /api/events/reviews?kind=&status=` | Admin | theo thứ tự nộp; bỏ bản đã vô hiệu; mặc định đang mở → `Page<ReviewQueueItem>` | | UC-18 / FR-45, 51 / SCR-11 |
| E17 | `GET /api/events/reviews/{id}` | Admin | → `ReviewDetail` | | UC-18 / FR-46 / SCR-12 |
| E18 | `POST /api/events/reviews/{id}/start` | Admin | → `ReviewSummary` (`InReview`, không khóa độc quyền; gọi lại vô hại) | `already_decided` | UC-18 / FR-46 / SCR-12 |
| E19 | `POST /api/events/reviews/{id}/decision` | Admin | `{ expectedVersion, approve, note }` → `ReviewSummary` | `already_decided`, `stale_version`, `review_invalidated`, `cutoff_passed`, `capacity_below_registered` | UC-18 / FR-47–49 / SCR-12 |

## 5. Module `registrations` (CMP-04, CMP-06)

| # | Method, đường dẫn | Quyền | Request → Response | Lỗi riêng | UC / FR / SCR |
|---|---|---|---|---|---|
| R1 | `POST /api/registrations/events/{eventId}` | User | — → 201 `Participation`; đang Registered/Pending thì 200 trả trạng thái hiện tại | `event_full`, `registration_closed`, `event_cancelled`, `event_not_published` | UC-10 / FR-24–28, 31, 32 / SCR-04, 05 |
| R2 | `GET /api/registrations/events/{eventId}` | User | trạng thái của chính mình → `{ participation: Participation \| null }` | | UC-10 / FR-14, 32 / SCR-04, 05 |
| R3 | `POST /api/registrations/events/{eventId}/cancel` | User (bản ghi của mình) | `{ expectedCycle }` → `Participation` | `stale_cycle`, `not_cancellable`, `cancellation_closed` | UC-11 / FR-29–31 / SCR-04, 06 |
| R4 | `GET /api/registrations/mine` | Student | → `Page<Participation & { event: { id, title, location, startAt, status, cancellationReason? }, history: { cycle, from, to, at }[] }>` | | UC-13 / FR-36, 37 / SCR-06 |
| R5 | `GET /api/registrations/events/{eventId}/roster?q=&status=` | Owner | `q` khớp tên hoặc MSSV → `Page<{ fullName, mssv: string\|null, email, status, requestedAt }> & { counts: { registered, pending, cancelled, rejected, capacity } }` | | UC-12 / FR-33–35, 37 / SCR-10 |
| R6 | `POST /api/registrations/release-tick` | Bí mật trong header `X-Release-Secret` | — → `{ processed: number }`; gọi lại vô hại | 401 `unauthorized` | — / FR-26 / ADR-005 |

R1 trả `status` thật: `Registered` (có MSSV, còn chỗ) hoặc `PendingConfirmation` (không giữ chỗ). Hết chỗ là lỗi `event_full`, **không** tạo bản ghi và không tạo thông báo. Mất kết nối thì gọi R2 để đọc lại.
`counts` của R5 tính trên toàn sự kiện, không phụ thuộc bộ lọc.

## 6. Module `notifications` (CMP-05)

```ts
Notification = { id; kind: NoticeKind; subject; body; eventId: number | null;
                 createdAt; readAt: string | null }
```

| # | Method, đường dẫn | Quyền | Request → Response | Lỗi riêng | UC / FR / SCR |
|---|---|---|---|---|---|
| N1 | `GET /api/notifications` | User | mới nhất trước → `Page<Notification> & { unreadCount }` | | UC-14 / FR-41, 43 / SCR-07 |
| N2 | `GET /api/notifications/unread-count` | User | → `{ unreadCount }` | | UC-14 / FR-41 / huy hiệu chuông |
| N3 | `POST /api/notifications/{id}/read` | Người nhận | → 204, gọi lại vô hại | | UC-14 / FR-41, 43 / SCR-07 |
| N4 | `POST /api/notifications/read-all` | User | → `{ updated: number }` | | UC-14 / FR-41, BR-20 / SCR-07 |
| N5 | `POST /api/notifications/events/{eventId}/messages` | Owner | `{ subject (≤120), body (≤2000) }` → `{ recipientCount }` | `event_not_published`, `no_recipients` | UC-15 / FR-39 / SCR-10 |
| N6 | `POST /api/notifications/broadcasts` | Admin | `{ subject (≤120), body (≤2000) }` → `{ recipientCount }` | | UC-16 / FR-40 / SCR-14 |
| N7 | `GET /api/notifications/following/{organizerId}` | Student | → `{ following: boolean }` | | UC-23 / FR-53 / SCR-04 |
| N8 | `PUT /api/notifications/following/{organizerId}` | Student | `{ follow: boolean }` → `{ following }`; lặp lại vô hại | `not_an_organizer` | UC-23 / FR-53 / SCR-04 |

N5/N6: giới hạn độ dài tính sau khi bỏ khoảng trắng đầu/cuối; rỗng thì 422.
Thông báo tự động N1–N7 (**UC-17**, FR-38, 42, 54) **không có endpoint**: chúng được ghi trong cùng giao dịch với nghiệp vụ gây ra.

## 7. Phủ UC

| UC | Endpoint | UC | Endpoint |
|---|---|---|---|
| 01 | A1 | 13 | R4 |
| 02 | A2, A4 | 14 | N1–N4 |
| 03 | A5–A8, A10, A11, E14, E15 | 15 | N5 |
| 04 | E1, E3, E4 | 16 | N6 |
| 05 | E2 | 17 | nội bộ, không endpoint |
| 06 | E7, E12, E13 | 18 | E16–E19 |
| 07 | E6, E8 | 19 | A7, A9 |
| 08 | E9 | 20 | A3 |
| 09 | E10 | 21 | E11 |
| 10 | R1, R2 (R6 xử lý Pending) | 22 | E5, E6 |
| 11 | R3 | 23 | N7, N8 |
| 12 | R5 | | |

## 8. Phủ màn hình

| SCR | Endpoint | SCR | Endpoint |
|---|---|---|---|
| 01 Login | A2 | 08 Organizer Dashboard | E5, E9–E11 |
| 02 Registration | A1 | 09 Create/Edit Event | E3, E6–E9, E12, E13 |
| 03 Event Discovery | E1, E3, E4, N2 | 10 Registrant List | R5, N5 |
| 04 Event Details | E2, R1–R3, N7, N8 | 11 Approval Queue | E16 |
| 05 Registration Confirmation | R1, R2 | 12 Event Review | E17–E19 |
| 06 My Registrations | R4, R3 | 13 Account Management | A7–A11 |
| 07 Notifications | N1–N4 | 14 Admin Notice | N6 |

## 9. Chỗ cần người quyết định

Các điểm dưới đây PA chưa nói rõ hoặc không khớp nhau. Nội dung ở trên là **đề xuất**, chưa phải quyết định.

1. **Từ khóa tìm kiếm:** PA2 FR-10 khớp tiêu đề hoặc mô tả; chữ gợi ý ở SCR-03 (PA3 §6) ghi "title, organizer, or description". Đang theo PA2.
2. **Màn hình thiếu:** chưa rõ User gửi yêu cầu Organizer ở đâu (A5, A6) và Admin duyệt tag ở đâu (E14, E15); PA3 cũng ghi SCR-03/SCR-09 chưa thể hiện phần tag.
3. **Endpoint ngoài thao tác PA3 §4.3** (thêm cho giao diện): A4, A6, A10, E3, E4, E6, E13, E18 (tách `markInReview` khỏi lệnh đọc), N2, N7.
4. **Phân trang mọi danh sách:** PA2 chỉ bắt buộc 10/trang cho khám phá sự kiện; mở rộng theo yêu cầu của người giao việc.
5. **404 thay vì 403** cho tài nguyên riêng của người khác.
6. **Gán MSSV và email trường:** BR-02 yêu cầu "verify the associated school-email mapping" nhưng chưa nói email tài khoản có bắt buộc trùng email trường không. Cần chốt trước CH-105; chưa đặt mã lỗi riêng.
7. **Vô hiệu hóa tài khoản:** có trạng thái `Disabled` nhưng không UC/FR nào đổi trạng thái này, nên không có endpoint.
8. **R6 và triển khai:** ADR-005 gọi endpoint bằng cron bên ngoài. Nhóm đang đề xuất không deploy cloud; quyết định đó cần đi qua change request, kể cả cách gọi R6.
9. **Độ dài tối đa** của tiêu đề, mô tả, địa điểm, tên tag, ghi chú: PA không quy định, hợp đồng không tự đặt.

## 10. Xác nhận

- [ ] Team Lead duyệt phụ lục
- [ ] Người làm frontend xác nhận đủ cho SCR-01…14
