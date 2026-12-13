# Kế hoạch triển khai chi tiết — Events Module (`back-end/app/events`)

* **Thành viên phụ trách:** Lưu Trọng Nghĩa (`24127463`) — Team Lead & Back-end Developer
* **Phạm vi tính năng:** **F02** (Khám phá sự kiện), **F03** (Quản lý sự kiện), **FR-52** (Danh mục & duyệt Tag)
* **Tài liệu tham chiếu:** `PA1-ProjectProposal-Plan_final.pdf`, `PA2-SoftwareRequirementsSpecification.pdf`, `PA3-SoftwareDesign.docx.pdf`, `Task_Asignment.md`

---

## 1. Cấu trúc thư mục & Trách nhiệm từng file

```text
back-end/app/events/
├── __init__.py       # Export router & EventService
├── router.py         # FastAPI APIRouter (/api/events, /api/organizer/events, /api/tags, /api/admin/tag-requests)
├── schemas.py        # Pydantic v2 Request/Response DTOs & field validation
├── service.py        # EventService (nghiệp vụ F02, F03, transaction, row-locking, kiểm tra thời gian)
├── tags.py           # Nghiệp vụ seed 10 tag mặc định, đề xuất tag & Admin duyệt tag (FR-52)
├── readme.md         # Mô tả tổng quan module
└── plan.md           # Tài liệu kế hoạch chi tiết này
```

---

## 2. Bảng CSDL & Index sử dụng (PA3 §5.2 – §5.3)

### Bảng chính do module thao tác
1. **`events`**: `id`, `owner_id`, `title`, `description`, `location`, `starts_at`, `ends_at`, `capacity`, `cutoff_at`, `image_url`, `status` (`Draft`, `PendingApproval`, `Rejected`, `Published`, `Cancelled`), `version`, `cancellation_reason`, `cancelled_at`, `created_at`.
2. **`event_tags`**: Composite PK `(event_id, tag_id)` — gắn các tag đã duyệt vào sự kiện hiện tại.
3. **`tags`**: `id`, `name`, `created_at` — unique theo `LOWER(BTRIM(name))` (`uq_tags_normalized_name`).
4. **`tag_requests`**: `id`, `proposer_id`, `proposed_name`, `status` (`Pending`, `Approved`, `Rejected`), `submitted_at`, `decided_by`, `decision_note`, `decided_at`, `approved_tag_id`.
5. **`event_reviews`**: `id`, `event_id`, `kind` (`InitialSubmission`, `PublishedRevision`), `status` (`PendingReview`, `InReview`, `Approved`, `Rejected`), `base_event_version`, `version`, `proposed_*`, `submitted_at`, `reviewer_id`, `decision_note`, `decided_at`, `invalidated_at`.
6. **`review_tags`**: Composite PK `(review_id, tag_id)` — snapshot tag của bản gửi duyệt / bản chỉnh sửa.

### Bảng liên kết (phối hợp với module khác)
* **`participations` & `participation_changes`**: Đọc số lượng `Registered` để tính chỗ trống (`remaining_seats = capacity - registered_count`), kiểm tra quyền xem chi tiết sự kiện `Cancelled`, và cập nhật hàng loạt sang `CancelledByOrganizer` khi hủy sự kiện.
* **`notification_messages` & `notifications`**: Gọi `NotificationService.recordOutcome` trong **cùng transaction** để gửi `N4` khi hủy sự kiện.

### Index quan trọng cần đảm bảo (từ `models/`)
* `ix_events_public_start` trên `events(starts_at, id) WHERE status = 'Published'` (phục vụ `discover` đạt `P95 <= 1s`).
* `ix_events_owner` trên `events(owner_id, status, starts_at, id)` (phục vụ `myEvents`).
* `ix_event_tags_tag` trên `event_tags(tag_id, event_id)` (phục vụ lọc theo tag).
* `uq_event_reviews_open` trên `event_reviews(event_id) WHERE status IN ('PendingReview', 'InReview') AND invalidated_at IS NULL` (đảm bảo tối đa 1 revision mở/sự kiện).
* `uq_tags_normalized_name` trên `tags(LOWER(BTRIM(name)))`.

---

## 3. Thiết kế REST API (`router.py`)

### A. Public Discovery & Tags (F02)

| Method | Endpoint | Auth | Mô tả | Mã lỗi chính |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/events` | Public | Danh sách sự kiện `Published`, phân trang cố định **10/trang**, tìm kiếm & lọc `AND`.<br>**Query:** `page=1`, `q`, `start_date`, `end_date`, `organizer_id`, `available` (`bool`), `tag_ids` (`list[int]`). | `400`/`422` (ngày bắt đầu > ngày kết thúc, tham số sai) |
| `GET` | `/api/events/{event_id}` | Optional JWT | Chi tiết sự kiện `Published` (hoặc `Cancelled` nếu user đăng nhập từng có bản ghi tham gia). Trả thêm trạng thái tham gia của chính user đó. | `404` (không tồn tại hoặc không có quyền xem sự kiện chưa Published) |
| `GET` | `/api/tags` | Public | Danh sách toàn bộ tag đã được Admin duyệt (dùng cho bộ lọc `SCR-03` & form tạo/sửa `SCR-09`). | — |

### B. Organizer Event Management (F03)

| Method | Endpoint | Auth | Mô tả | Mã lỗi chính |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/organizer/events` | Active User (Current hoặc Former Organizer) | `My Events` (`SCR-08`): danh sách sự kiện sở hữu, lọc theo `status`, kèm `registered_count`, `capacity`, trạng thái revision & lý do từ chối. Trả cờ `is_read_only` nếu đã bị thu hồi quyền Organizer. | `401`, `403` (không phải Organizer và không có sự kiện cũ) |
| `POST` | `/api/organizer/events` | `require_organizer` | Tạo sự kiện nháp (`Draft`). | `401`, `403`, `422` (lỗi validate trường, cutoff ngoài 24–168h, tag chưa duyệt) |
| `PUT` | `/api/organizer/events/{event_id}` | `require_organizer` + Owner | Chỉnh sửa sự kiện (yêu cầu `expected_version`).<br>• `Draft`/`Rejected`: sửa trực tiếp.<br>• `Published`: tạo `PublishedRevision` (`PendingReview`) riêng, giữ nguyên bản công khai. | `403`, `404`, `409` (stale version / đã có revision mở / trạng thái `PendingApproval` hoặc `Cancelled`), `422` (`capacity < registered_count` hoặc cutoff không hợp lệ) |
| `POST` | `/api/organizer/events/{event_id}/submit` | `require_organizer` + Owner | Gửi duyệt sự kiện `Draft`/`Rejected` trước hạn `C` → `PendingApproval` + tạo `event_reviews` (`InitialSubmission`). | `403`, `404`, `409` (sai trạng thái / stale version), `422` (quá hạn `C` hoặc thiếu dữ liệu) |
| `POST` | `/api/organizer/events/{event_id}/cancel` | `require_organizer` + Owner | Hủy sự kiện `Published` kèm `reason` (không rỗng) khi `t <= S - 24h`. Atomic hủy revision mở, chuyển `Registered`/`PendingConfirmation` → `CancelledByOrganizer` và gửi `N4`. | `403`, `404`, `409` (không phải `Published`), `422` (thiếu lý do hoặc `t > S - 24h`) |
| `DELETE` | `/api/organizer/events/{event_id}` | `require_organizer` + Owner | Xóa vĩnh viễn sự kiện **chỉ khi `status == Draft`**. | `403`, `404`, `409` (không ở trạng thái `Draft`) |

### C. Tag Proposal & Admin Moderation (FR-52)

| Method | Endpoint | Auth | Mô tả | Mã lỗi chính |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/organizer/tag-requests` | `require_organizer` | Organizer đề xuất tag mới (không gắn ngay vào sự kiện). | `403`, `409` (trùng tag đã duyệt hoặc trùng đề xuất `Pending`), `422` |
| `GET` | `/api/admin/tag-requests` | `require_admin` | Admin xem danh sách đề xuất tag, lọc theo `status` (`Pending`/`Approved`/`Rejected`). | `401`, `403` |
| `POST` | `/api/admin/tag-requests/{request_id}/decision` | `require_admin` | Admin duyệt hoặc từ chối đề xuất tag kèm `decision_note` bắt buộc. Nếu duyệt → tạo bản ghi trong `tags` và gán `approved_tag_id`. | `403`, `404`, `409` (đã quyết định / trùng tên chuẩn hóa), `422` (ghi chú rỗng) |

---

## 4. Chi tiết Functions & Business Logic (`service.py` & `tags.py`)

Bám sát đặc tả lớp `EventService` trong PA3 (§4.3.6) và quy tắc `BR-04`–`BR-17`:

### 4.1. `EventService` (`service.py`)

1. **`discover(filter: EventFilter, page: int = 1) -> EventPage`**
   * Luôn lọc cứng `events.status == 'Published'`.
   * Tính `registered_count` từ bảng `participations` (`status == 'Registered'`).
   * Kết hợp các điều kiện lọc bằng **`AND`**:
     * `q`: `ILIKE` trên `title` hoặc `description`.
     * `start_date` / `end_date`: kiểm tra `start_date <= end_date` (nếu ngược → raise 422), lọc theo `starts_at` theo múi giờ `Asia/Ho_Chi_Minh`.
     * `organizer_id`: `events.owner_id == organizer_id`.
     * `available == True`: `now < events.cutoff_at` AND `registered_count < events.capacity`.
     * `tag_ids`: sự kiện chứa các tag đã duyệt tương ứng (join `event_tags`).
   * Sắp xếp cố định: `ORDER BY events.starts_at ASC, events.id ASC`.
   * Phân trang cố định: `LIMIT 10 OFFSET (page - 1) * 10`. Trả kèm `total`, `page`, `page_size=10`, `total_pages`.

2. **`details(principal: Principal | None, event_id: int) -> EventView`**
   * Đọc sự kiện theo `event_id` cùng danh sách `tags` và `registered_count`.
   * Quy tắc hiển thị:
     * Nếu `status == 'Published'`: cho phép mọi người xem.
     * Nếu `status == 'Cancelled'`: chỉ cho phép nếu `principal` tồn tại và user có bản ghi trong `participations` cho sự kiện này (trả kèm `cancellation_reason`).
     * Các trạng thái khác (`Draft`, `PendingApproval`, `Rejected`): trả `404` trên public endpoint (trừ endpoint quản lý của chủ sở hữu/Admin).
   * Nếu đã đăng nhập: đính kèm `my_participation` (trạng thái hiện tại, `cycle_no`) và cờ `is_following_organizer` (chỉ nếu user có MSSV).

3. **`create_draft(principal: Principal, data: EventCreate) -> Event`**
   * Kiểm tra `IdentityService.require_organizer(tx, principal)`.
   * Validate thời gian bằng giờ server `Clock.now()` (không tin giờ client):
     * `starts_at > now`, `ends_at > starts_at`, `capacity > 0`.
     * `cutoff_at`: nếu không truyền → mặc định `starts_at - 72h`; bắt buộc thỏa `24h <= (starts_at - cutoff_at) <= 168h`.
   * Kiểm tra tất cả `tag_ids` đều tồn tại trong bảng `tags` (đã duyệt).
   * Insert vào `events` (`status='Draft'`, `version=1`) và `event_tags` trong 1 transaction.

4. **`edit_event(principal: Principal, event_id: int, expected_version: int, data: EventUpdate) -> EditOutcome`**
   * Mở transaction, **khóa dòng sự kiện** (`SELECT ... FOR UPDATE`), đọc `event`, `registered_count` và `open_revision`.
   * Kiểm tra `IdentityService.require_owner(tx, principal, event)` và `event.version == expected_version` (nếu lệch → `409 Conflict`).
   * Validate toàn bộ trường, `tag_ids` đã duyệt, và `data.capacity >= registered_count`.
   * Phân nhánh theo `event.status`:
     * **`Draft` / `Rejected`:** Cập nhật trực tiếp `events` & `event_tags`, tăng `version += 1`. Không gửi thông báo.
     * **`Published`:**
       * Nếu tất cả trường giống hệt bản hiện tại → **no-op** (không tạo revision, không gửi thông báo).
       * Nếu đã có `open_revision` → từ chối `409`.
       * Kiểm tra `now < event.cutoff_at` AND `now < data.cutoff_at`.
       * **Không sửa bảng `events`**, tạo bản ghi mới trong `event_reviews` (`kind='PublishedRevision'`, `status='PendingReview'`, `base_event_version=event.version`, `version=1`) + `review_tags`.
     * **`PendingApproval` / `Cancelled`:** Từ chối `409`.

5. **`submit_event(principal: Principal, event_id: int, expected_version: int) -> ReviewAttempt`**
   * Khóa dòng sự kiện, kiểm tra chủ sở hữu, `event.version == expected_version`, `event.status in ('Draft', 'Rejected')`.
   * Kiểm tra dữ liệu đầy đủ và `now < event.cutoff_at` (`BR-07`).
   * Chuyển `events.status = 'PendingApproval'`, tăng `version += 1`, tạo bản ghi `event_reviews` (`kind='InitialSubmission'`, `status='PendingReview'`) + `review_tags`.

6. **`cancel_event(principal: Principal, event_id: int, reason: str) -> Event`**
   * Khóa dòng sự kiện (`forCancellation`), kiểm tra chủ sở hữu.
   * **Idempotency:** Nếu `event.status == 'Cancelled'` → trả về trạng thái `Cancelled` hiện tại, không gửi lại `N4`.
   * Kiểm tra `event.status == 'Published'`, `reason.strip() != ""`, và **`now <= event.starts_at - timedelta(hours=24)`** (đúng mốc 24h vẫn hợp lệ).
   * Trong **cùng 1 transaction**:
     1. Cập nhật `events.status = 'Cancelled'`, `cancellation_reason = reason.strip()`, `cancelled_at = now`, `version += 1`.
     2. Cập nhật `event_reviews.invalidated_at = now` cho mọi revision đang mở (`status IN ('PendingReview', 'InReview') AND invalidated_at IS NULL`).
     3. Lấy snapshot tất cả `participations` của sự kiện đang có `status IN ('Registered', 'PendingConfirmation')`.
     4. Chuyển các bản ghi trong snapshot sang `CancelledByOrganizer`, ghi thêm lịch sử vào `participation_changes` (giữ nguyên các bản ghi `CancelledByUser` / `RejectedFull` trước đó).
     5. Gọi `NotificationService.record_outcome(tx, key=f"event_cancel:{event_id}", recipients=snapshot_user_ids, kind="N4", ...)` để lưu thông báo `N4`.
   * Commit transaction.

7. **`delete_draft(principal: Principal, event_id: int) -> None`**
   * Khóa dòng sự kiện, kiểm tra chủ sở hữu và `event.status == 'Draft'`.
   * Xóa bản ghi liên quan (`event_tags`) và xóa `events`. Từ chối `409` nếu ở bất kỳ trạng thái nào khác.

8. **`my_events(principal: Principal, status: EventStatus | None = None) -> list[EventView]`**
   * Kiểm tra user là Current Organizer **hoặc** có ít nhất 1 sự kiện sở hữu trước đó (Former Organizer).
   * Truy vấn `events` theo `owner_id == principal.user_id` (lọc thêm `status` nếu có), join `registered_count`, bản ghi `event_reviews` mới nhất (trạng thái revision, `decision_note`, `decided_at`).
   * Đính kèm cờ `can_manage = user.can_organize()` để UI hiển thị chế độ read-only khi bị thu hồi quyền.

### 4.2. Tag Service (`tags.py`)

1. **`seed_default_tags(db)`**: Khởi tạo đúng **10 tag mặc định** (idempotent) gồm: `DRL`, `Mandatory`, `Business`, `Study Abroad`, `Scholarship`, `Technology`, `Workshop`, `Seminar`, `Club Activity`, `Career` *(có thể chốt tên 5 tag còn lại với nhóm)*.
2. **`list_approved_tags(db)`**: Trả danh sách `tags` sắp xếp theo tên.
3. **`request_tag(principal, name)`**: Trim & kiểm tra không rỗng; kiểm tra trùng chuẩn hóa `LOWER(BTRIM(name))` với `tags` đã duyệt và với `tag_requests` đang `Pending` của cùng user; tạo bản ghi `Pending`.
4. **`list_tag_requests(principal, status)`**: Yêu cầu `require_admin`, trả danh sách đề xuất kèm thông tin người đề xuất & ghi chú quyết định.
5. **`decide_tag(principal, request_id, approve, note)`**: Yêu cầu `require_admin`, `note.strip() != ""`, trạng thái hiện tại là `Pending`. Nếu `approve=True`: kiểm tra trùng lặp chuẩn hóa một lần nữa, insert vào `tags`, cập nhật `tag_requests.approved_tag_id`, `status='Approved'`, `decided_by`, `decision_note`, `decided_at`.

---

## 5. Pydantic Schemas (`schemas.py`)

* **`EventBase` / `EventCreate` / `EventUpdate`:** `title`, `description`, `location`, `starts_at`, `ends_at`, `capacity` (`gt=0`), `cutoff_at` (`Optional[datetime]`), `image_url` (`Optional[HttpUrl]`), `tag_ids` (`list[int]`). `EventUpdate` bắt buộc có `expected_version: int`.
* **`EventSubmitRequest`:** `expected_version: int`.
* **`EventCancelRequest`:** `reason: str` (non-blank after strip).
* **`EventCardItem` & `EventPageResponse`:** Dữ liệu thẻ sự kiện (`SCR-03`) + metadata phân trang (`items`, `total`, `page`, `page_size=10`, `total_pages`).
* **`EventDetailResponse`:** Đầy đủ thông tin sự kiện, `tags`, `registered_count`, `remaining_seats`, `cancellation_reason`, `my_participation`, `is_following_organizer`.
* **`MyEventItem`:** Thông tin sự kiện sở hữu + `registered_count` + `latest_review` (`status`, `kind`, `decision_note`, `decided_at`) + `can_manage`.
* **`TagResponse` / `TagRequestCreate` / `TagDecisionRequest` / `TagRequestResponse`**.

---

## 6. Kế hoạch thực hiện từng bước (Implementation Plan)

### Bước 1: Chuẩn bị & Khung module (Ngày 1)
* [ ] Đồng bộ với Nguyễn Trường Sơn sau khi merge `core/`, `models/`, `auth/` (kiểm tra đủ 16 bảng, 12 index, `get_db`, `Clock`, `require_organizer`, `require_admin`).
* [ ] Viết `schemas.py` và `tags.py` (kèm script/hàm seed 10 tag mặc định).
* [ ] Dựng khung `router.py` và gắn vào `main.py`.

### Bước 2: Triển khai F02 — Khám phá sự kiện công khai (Ngày 2)
* [ ] Viết `EventService.discover` (phân trang 10/trang, tìm kiếm `ILIKE`, lọc kết hợp `AND` theo ngày/Organizer/chỗ trống/tag).
* [ ] Viết `EventService.details` (xử lý visibility cho `Published` vs `Cancelled` có lịch sử tham gia, ẩn thông tin người khác).
* [ ] Viết API `GET /api/events`, `GET /api/events/{id}`, `GET /api/tags`.

### Bước 3: Triển khai F03 — Vòng đời sự kiện & Published Revisions (Ngày 3–4)
* [ ] Viết `create_draft`, `delete_draft`, `my_events` (bao gồm chế độ read-only cho Former Organizer).
* [ ] Viết `edit_event` (xử lý khóa dòng, `expected_version`, phân tách sửa `Draft`/`Rejected` vs tạo `PublishedRevision`).
* [ ] Viết `submit_event` (validate trước hạn `C`, tạo `InitialSubmission`).
* [ ] Viết `cancel_event` (kiểm tra `t <= S - 24h`, atomic invalidate revision + chuyển trạng thái `participations` + gọi `NotificationService.record_outcome` gửi `N4`).
* [ ] Hoàn thiện API quản lý Tag (`request_tag`, `list_tag_requests`, `decide_tag`).

### Bước 4: Kiểm thử & Tích hợp (Ngày 5)
* [ ] Phối hợp với Phạm Nhựt Anh viết Pytest cho F02/F03:
  * Test lọc `AND`, phân trang 10/trang, ngày ngược.
  * Test `edit_event` khi `Published` không làm thay đổi bản công khai; test `expected_version` cũ bị `409`.
  * Test `cancel_event` tại đúng `S - 24h` (pass), sau `S - 24h` (fail), gọi lại lần 2 không gửi trùng `N4`.
  * Test Former Organizer chỉ xem được `myEvents` (read-only), bị chặn sửa/xóa/tạo.
  * Test tải nhẹ `GET /api/events` đạt `P95 <= 1s` với 100–200 sự kiện mẫu.
* [ ] Phối hợp với Hoàng Anh Quân ghép API cho `SCR-03`, `SCR-04`, `SCR-08`, `SCR-09` và bổ sung UI đề xuất/duyệt Tag (`G-03`).

### Bước 5: Triển khai Cloud & Bàn giao (Tuần 10 — `WP 1.5.8`)
* [ ] Deploy Front-end (Vercel), Back-end (Render), PostgreSQL (Neon).
* [ ] Cấu hình external cron scheduler (GitHub Actions / `cron-job.org`) gọi webhook nội bộ 5 phút/lần kèm shared secret cho `PriorityReleaseTask` (`ADR-005` / `G-05`).
* [ ] Seed tài khoản test, quay video demo ≤ 10 phút và hoàn thiện PA5 Report.
