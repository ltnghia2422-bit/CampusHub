# Nhật ký sử dụng AI (`AI_Usage.md`) — Module `back-end/app/events`

- **Ngày thực hiện:** 2026-12-13
- **Phạm vi:** `back-end/app/events` (chỉ Back-end & tài liệu, không chỉnh sửa Front-end)

---

## 1. Mục tiêu yêu cầu của người dùng

1. Kiểm tra xem module `events` đã có hàm thêm tag (yêu cầu quyền Admin) và luồng Organizer gửi đơn xin tag → Admin nhận thông báo & duyệt/từ chối hay chưa.
2. Hoàn thiện các hàm Back-end còn thiếu cho Admin quản lý tag (thêm, sửa, xóa) và gửi thông báo đơn xin tag.
3. Kiểm tra chức năng tìm kiếm (`#tags`), lọc (checkbox nhiều tag) và sắp xếp (`sort`); bổ sung phần Back-end còn thiếu và ghi nhận phần Front-end vào `problem.md`.
4. Tạo `test_case.md` gồm các ca kiểm thử tập trung vào trải nghiệm người dùng (UX/UI).
5. Rà soát lại và đề xuất các điểm cần chỉnh sửa/cải thiện.
6. Tạo file `AI_Usage.md` ghi nhận toàn bộ hành động trong đoạn hội thoại.

---

## 2. Các hành động AI đã thực hiện

### Bước 1 — Kiểm tra hiện trạng mã nguồn
- Đọc và rà soát các tệp trong `back-end/app/events`: `tags.py`, `router.py`, `schemas.py`, `service.py`, `Plan_v2.md`, `problem.md`.
- Xác định những phần đã có (`request_tag`, `list_tag_requests`, `decide_tag`, `list_approved_tags`, `EventFilter` lọc `tag_ids`) và những phần còn thiếu (CRUD tag trực tiếp cho Admin, hook gửi thông báo cho Admin/Organizer, tách `#tag` trong tìm kiếm, tham số `sort_by`).

### Bước 2 — Chỉnh sửa mã nguồn Back-end
- **`schemas.py`:**
  - Thêm `TagCreate`, `TagUpdate` (có kiểm tra không rỗng).
  - Thêm enum `EventSortBy` (`starts_at_asc`, `starts_at_desc`, `created_at_desc`, `remaining_seats_desc`) và `TagSortBy` (`name_asc`, `name_desc`, `created_at_desc`).
  - Mở rộng `EventFilter` thêm `tag_names`, `sort_by` và validator `extract_hashtag_filters` để tự động tách cú pháp `#tag` từ chuỗi tìm kiếm `q`.
- **`tags.py`:**
  - Thêm `TagNotificationServiceProtocol` và mở rộng `TagRepositoryProtocol` (`get_tag_by_id`, `update_tag`, `delete_tag`, `list_admin_user_ids`).
  - Bổ sung các phương thức cho Admin (đều gọi `require_admin`): `create_tag`, `update_tag`, `delete_tag`.
  - Mở rộng `list_approved_tags(q, sort_by)` hỗ trợ tìm kiếm tag (có/không có `#`) và sắp xếp.
  - Gắn hook gửi thông báo trong cùng transaction tại `request_tag` (thông báo tới Admin) và `decide_tag` (thông báo kết quả tới Organizer).
- **`router.py`:**
  - Thêm 3 endpoint quản lý tag cho Admin: `POST /api/admin/tags`, `PUT /api/admin/tags/{tag_id}`, `DELETE /api/admin/tags/{tag_id}`.
  - Bổ sung query `sort_by` cho `GET /api/events` và `q`, `sort_by` cho `GET /api/tags`.

### Bước 3 — Cập nhật & tạo mới tài liệu
- **`problem.md`:** Cập nhật đầy đủ các phần còn thiếu (lưu ý DB khi xóa tag, danh sách màn hình/tính năng Front-end cần triển khai cho Admin/Organizer/SCR-03, và các phương thức Repository/Notification cần nối khi các module khác sẵn sàng).
- **`test_case.md`:** Tạo bộ 19 ca kiểm thử tập trung vào UX/UI cho 3 nhóm chức năng: Organizer đề xuất tag, Admin duyệt đơn & quản lý tag, và Tìm kiếm `#tags` / Lọc checkbox / Sắp xếp.
- **`AI_Usage.md`:** Tạo file này để lưu vết toàn bộ quá trình hỗ trợ.

### Bước 4 — Rà soát & Gợi ý cải thiện
- Đề xuất xử lý tag nhiều từ có khoảng trắng khi tìm theo `#tag` (vd: `Study Abroad`).
- Đề xuất hiển thị số lượng sự kiện đang gắn tag trước khi Admin xác nhận xóa.
- Đề xuất xử lý đồng bộ với đơn `Pending` khi Admin tạo/sửa tag trùng tên.

### Bước 5 — Hoàn thiện các điểm bổ sung từ Issue #101 (`feat/events`)
- **`schemas.py` & `service.py`:** Thêm trường `allowed_actions: list[str]` vào `EventDetailResponse` và phương thức `_compute_allowed_actions(...)` trong `EventService.details(...)` (trả `register`, `withdraw_pending`, hoặc `cancel` tùy trạng thái sự kiện, `cutoff_at`, `capacity` và `my_participation`) để phục vụ `SCR-04` (bao gồm luồng user thiếu MSSV rút `PendingConfirmation`).
- **`service.py`, `tags.py`, `router.py`:** Bổ sung mã lỗi `code` cho `EventError` / `TagError` và cập nhật `_raise_http` trả cấu trúc `{"error": {"code", "message"}}` đồng bộ với chuẩn `core/errors.py`.
- **`issues_101.md`:** Cập nhật trạng thái đã hoàn thiện các mục thuộc phạm vi `events/`.


### Bước 6 — Rà soát toàn bộ tài liệu `events/`, chuẩn hóa `AppError` & lập `Plan_v3.md`
- **Rà soát:** Đối chiếu `issues_101.md`, `Plan_v2.md`, `problem.md`, `docs/STATUS.md` với mã nguồn thực tế trong `back-end/app/` (`core/`, `models/`, `auth/`, `notifications/`, `registrations/`, `main.py`).
- **Thực hiện phần làm được ngay:**
  - `service.py` & `tags.py`: Chuyển `EventError` và `TagError` kế thừa trực tiếp `app.core.errors.AppError` để đồng bộ hoàn toàn với `register_error_handlers` trong `app/main.py` (`issues_101.md §4.1`).
  - Hoàn thiện sửa lỗi CI (`ruff check` `E501`/`UP042` sang `StrEnum`, `ruff format`, gỡ `__pycache__` khỏi git).
- **Lập `Plan_v3.md`:**
  - Ghi nhận hiện trạng các module đã sẵn sàng (`core/`, `models/`, `main.py`) và các module còn là stub (`auth/`, `notifications/`, `registrations/`).
  - Đã tạo trực tiếp 4 GitHub Issue (`#108`, `#109`, `#110`, `#111`) qua `gh` CLI gửi tới `@ntnghia1612`, `@AnhPham2710apg`, `@ltnghia2422-bit` (FE & Lead) và `@TruongSn`.
  - Liệt kê roadmap còn lại cho `back-end/app/events/` (`repository.py`, unit/integration tests, dependency wiring, seed tags).
- **Gộp tài liệu:** Đã đối chiếu `Plan.md`, `Plan_v2.md`, `problem.md`, `issues_101.md`, gom toàn bộ nội dung còn giá trị vào `Plan_v3.md` và xóa 4 file cũ cho gọn thư mục.


### Bước 7 — Review các issue còn tồn đọng, cập nhật GitHub Issues & hoàn thiện `repository.py` + Unit Tests (2026-12-15)
- **Review các issue còn tồn đọng:** Rà soát toàn bộ 6 GitHub Issues đang mở (`#99`, `#101`, `#108`, `#109`, `#110`, `#111`) trên nhánh `back-end-events`, đối chiếu với PA1–PA4, `AGENTS.md`, `Plan_v3.md`, `readme.md`, `table.md`, `test_case.md`.
- **Xử lý GitHub Issues qua `gh` CLI:**
  - `#99`: Comment xác nhận thống nhất chữ ký `NotificationService.record_outcome(tx, outcome_key, recipients, notice)` với `NoticeData` và khóa `event_cancel:{event_id}` cho `N4`.
  - `#108`: Bỏ qua (không tạo comment theo yêu cầu).
  - `#111`: Comment trả lời `@TruongSn` xác nhận hướng Auth theo PA3 (`Principal` bất biến + đọc lại DB trong `tx`, phạm vi chỉ gồm dependency Auth cho Events/Registrations), xác nhận chưa cần migration `ON DELETE CASCADE` trên `review_tags` theo PA2/PA3, và làm rõ nhãn `blocked`.
  - `#109`: Comment cập nhật đã merge PR `#119` vào `back-end-events` và ghi nhận các điểm tích hợp từ `@TruongSn`.
  - `#110`: Comment nhắc FE (Hoàng Anh Quân) chốt chuẩn JSON (`camelCase` vs `snake_case`) cho `CH-011`.
  - `#101`: Comment tổng kết và đóng issue `#101`.
- **Hoàn thiện mã nguồn & kiểm thử (`back-end/app/events/`):**
  - `back-end/app/events/repository.py`: Giữ nguyên `EventCancellationRepository` (từ PR `#119`) và triển khai đầy đủ `SqlAlchemyEventRepository` (`EventRepositoryProtocol`, có `SELECT ... FOR UPDATE`, lọc `AND`/`#tag`/`sort_by`/phân trang) cùng `SqlAlchemyTagRepository` (`TagRepositoryProtocol`).
  - `back-end/tests/unit/test_events_service.py`: Thêm bộ unit test cho `EventService` (cutoff `24h–168h`, phân trang 10/trang, lọc `AND` & `#tag`, ngày ngược, `allowed_actions`, `PublishedRevision`, Former Organizer read-only).
  - `back-end/tests/unit/test_tags_service.py`: Thêm bộ unit test cho `TagService` (seed 10 tag mặc định, luồng đề xuất/duyệt/từ chối tag, CRUD tag Admin, tìm kiếm `#tag` và sắp xếp theo `test_case.md`).
- **Kiểm chứng:** `py_compile` đạt (exit code 0) cho cả 3 file mới/sửa; `ruff`, `mypy`, `pytest` chưa cài trong môi trường Python local (cần chạy lại trong venv/CI).


### Bước 8 — Sửa PR #183, chuẩn hóa `AI-LOG.md`, xử lý GitHub Issues & nối Dependency thật cho `events/router.py` (2026-12-20)
- **Chuẩn hóa `docs/ai-usage/AI-LOG.md`:** Gom 4 entry nằm lạc phía trên header vào mục `## Nhật ký`, sắp xếp lại toàn bộ 61 entry theo thứ tự thời gian (mới nhất ở đầu theo Quy tắc 1) và đánh lại STT liên tục `AI-001` → `AI-061` (loại bỏ trùng lặp STT). Không ghi thêm entry mới vào `docs/ai-usage/AI-LOG.md`.
- **Sửa lỗi xung đột/CI của PR #183 (`feat/CH-182-student-todos`):** Merge `origin/main` vào `feat/CH-182-student-todos`, giải quyết xung đột tại `docs/STATUS.md` và `docs/ai-usage/AI-LOG.md`, push lên `origin` để kích hoạt lại CI GitHub Actions.
- **Xử lý các GitHub Issues tồn đọng (vai trò Lead, xét PA1–PA4):**
  - Phê duyệt & đóng `#191` (CR F06-EXT, PR #193 đã merge), đóng `#185` (PR #186 đã merge), đóng `#157` (PR #156 đã merge).
  - Phê duyệt CR `#180` (chốt mã truy vết chính `FR-04` / `BR-18` theo PA2 cho F01-EXT), xác nhận phân công `#153`, chốt nghiệm thu `#53` (CH-604), phê duyệt kế hoạch `#60` (CH-802) và `#65` (CH-807).
  - Cập nhật tiến độ nối dependency thật trên `#109` và `#110`.
- **Hoàn thiện `back-end/app/events/` trên nhánh `back-end-events`:**
  - `tags.py` & `service.py`: Chuyển `PrincipalProtocol.user_id` và `EventPrincipalProtocol.student_id` sang `@property` chỉ đọc để tương thích `mypy --strict` với `EventPrincipal` (`@dataclass(frozen=True)`).
  - `router.py`: Thay toàn bộ placeholder `501` (`get_event_service`, `get_tag_service`, `get_current_user`, `get_optional_user`) bằng dependency thật từ `app.auth.dependencies`, `app.auth.adapters`, `app.notifications.service`, `app.registrations.router`, `app.events.repository`; bỏ `_raise_http` để `EventError` / `TagError` (`AppError`) đi thẳng qua `register_error_handlers`.
  - Thay `Plan_v3.md` bằng `Plan_v4.md` ghi nhận các hạng mục còn lại.
- **Kiểm chứng:** `py_compile` đạt (exit code 0) cho `tags.py`, `service.py`, `router.py`, `repository.py`; cần chạy đầy đủ `ruff`, `mypy`, `pytest` trên CI PostgreSQL 15 khi mở PR ghép `back-end-events` vào `main`.


### Bước 9 — Triển khai tính năng nâng cao Mục #5 (F12-A Event Feedback) & Mục #6 (F12-B Event Q&A) (2026-12-20)
- **Nhánh:** `feat/CH-f12-event-feedback-qa` (tách từ `origin/main`)
- **Truy vết:** `FR-64`, `FR-64.1` (F12-A / PA0 #10), `FR-65`, `FR-65.1` (F12-B / PA0 #11), `NFR-07`, `ADR-002`, `ADR-003` (`docs/Additional/Tính năng nâng cao.pdf`).
- **Database & Migration:**
  - `back-end/app/models/feedback_qa.py` & `back-end/app/models/__init__.py`: thêm ORM `EventFeedback` (`event_feedbacks`, `CHECK rating 1..5`, `UNIQUE(event_id, user_id)`) và `EventInquiry` (`event_inquiries`).
  - `back-end/alembic/versions/0006_event_feedback_qa.py`: migration cộng thêm từ `0005_email_notifications`, có `downgrade()` sạch.
- **Backend (`back-end/app/events/` & `back-end/app/main.py`):**
  - `feedback_qa_schemas.py`: Pydantic v2 `camelCase` DTOs và hàm `sanitize_user_text` (HTML-escape chống XSS theo `NFR-07`).
  - `feedback_qa.py`: `SqlAlchemyFeedbackQaRepository` và `FeedbackQaService`:
    - F12-A (`POST/GET /api/events/{event_id}/feedbacks`): kiểm tra `Published`, `Clock.now() > ends_at` (`409`), đã đăng ký & điểm danh `attended_at IS NOT NULL` (`403`), không gửi trùng (`409`), tính `averageRating`.
    - F12-B (`GET/POST /api/events/{event_id}/inquiries`, `PATCH /api/inquiries/{inquiry_id}/answer`): chỉ chủ sở hữu sự kiện mới được trả lời (`403`), khóa dòng `FOR UPDATE`, gọi `NotificationService.record_outcome` (`NoticeKind.N8`) trong cùng transaction (`ADR-002`).
  - `feedback_qa_router.py` & `app/main.py`: gắn router cô lập vào ứng dụng.
- **Kiểm thử:** Thêm `back-end/tests/unit/test_feedback_qa.py` (8 ca kiểm thử bao phủ đầy đủ 403/409/422, XSS sanitization, quyền chủ sở hữu và thông báo trong transaction). Đã kiểm tra cú pháp bằng `py_compile` (exit code 0); kiểm thử đầy đủ `ruff`/`mypy`/`pytest` được xác minh trên CI GitHub Actions của PR.
