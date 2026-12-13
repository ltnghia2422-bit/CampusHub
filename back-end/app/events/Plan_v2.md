# Plan_v2 — Các phần chưa hoàn thành & Phụ thuộc còn thiếu (`back-end/app/events`)

* **Thành viên phụ trách:** Lưu Trọng Nghĩa (`24127463`)
* **Tham chiếu:** `Plan.md`, `AGENTS.md`, `table.md`

---

## 1. Tóm tắt phần đã hoàn thành trong `back-end/app/events/`

Đã triển khai hoàn chỉnh tầng schema, nghiệp vụ thuần (service) và khung REST API router theo đúng kiến trúc phân lớp (`router → service → repository`) và quy tắc `AGENTS.md`:

* `schemas.py`: Đầy đủ Pydantic v2 DTOs, enum trạng thái (`EventStatus`, `ReviewKind`, `ReviewStatus`, `TagRequestStatus`) và field/model validation (`start_date <= end_date`, `ends_at > starts_at`, non-blank text, dedup `tag_ids`, `expected_version >= 1`).
* `tags.py`: Danh sách 10 tag mặc định (`DEFAULT_TAGS`), chuẩn hóa tên tag (`normalize_tag_name`), `TagService` (`seed_default_tags`, `list_approved_tags`, `request_tag`, `list_tag_requests`, `decide_tag`) và các Protocol cho repository/auth/clock.
* `service.py`: Đầy đủ 8 nghiệp vụ của `EventService` (`discover`, `details`, `create_draft`, `edit_event`, `submit_event`, `cancel_event`, `delete_draft`, `my_events`), quy tắc cutoff `24h <= S - C <= 168h` (mặc định `S - 72h`), hủy sự kiện `t <= S - 24h` có idempotency, phát hiện no-op khi sửa sự kiện `Published`, khóa dòng thông qua repository protocol và gọi `NotificationService.record_outcome` trong cùng giao dịch.
* `router.py`: Đầy đủ 12 endpoint REST API cho F02, F03, FR-52 cùng cơ chế map domain exception sang mã HTTP (`403`, `404`, `409`, `422`).
* `__init__.py`: Export `router`, `EventService`, `TagService`, `DEFAULT_TAGS`.
* `table.md`: Đặc tả chi tiết 6 bảng chính + 4 nhóm bảng liên kết dưới dạng thông tin gửi Nguyễn Trường Sơn tạo DB chính.

---

## 2. Các phần chưa làm được & Danh sách phụ thuộc còn thiếu

Hiện tại toàn bộ các module khác trong `back-end/app/` (`core/`, `models/`, `auth/`, `registrations/`, `notifications/`) chỉ mới có file `readme.md`, chưa có mã nguồn, chưa có CSDL và chưa có `app/main.py`.

### A. Thiếu CSDL & ORM Models (Phụ trách: Nguyễn Trường Sơn — `models/`, `core/`)

1. **Chưa viết được SQLAlchemy Repository (`repository.py`) cho `EventRepositoryProtocol` và `TagRepositoryProtocol`:**
   * **Thiếu:** Các ORM model SQLAlchemy + migration Alembic cho 6 bảng (`events`, `tags`, `event_tags`, `tag_requests`, `event_reviews`, `review_tags`) và các bảng liên kết (`participations`, `participation_changes`, `organizer_follows`).
   * **Thiếu:** 5 index quan trọng đã nêu trong `Plan.md §2` (`ix_events_public_start`, `ix_events_owner`, `ix_event_tags_tag`, `uq_event_reviews_open`, `uq_tags_normalized_name`).
   * **Thiếu:** `core/database.py` (`get_db` / session management) và `core/clock.py` (`Clock` tiêm được theo giờ server / `Asia/Ho_Chi_Minh`).
   * **Việc cần làm sau khi có:** Tạo `back-end/app/events/repository.py` hiện thực `EventRepositoryProtocol` và `TagRepositoryProtocol` (sử dụng `SELECT ... FOR UPDATE` trong `get_event_for_update` và `get_tag_request_for_update`, lọc `ILIKE` + `AND` + `ORDER BY starts_at ASC, id ASC` trong `discover_published`, cập nhật atomic trong `cancel_event_atomic`).

### B. Thiếu xác thực & phân quyền (Phụ trách: Nguyễn Trường Sơn — `auth/`)

2. **Chưa nối được Dependency Authentication & Authorization trong `router.py`:**
   * **Thiếu:** `get_current_user`, `get_optional_user`, kiểu `Principal` (có `user_id`, `student_id`, `can_organize()`), và `IdentityService` (`require_organizer`, `require_admin`, `require_owner`).
   * **Trạng thái hiện tại:** Các hàm `get_event_service`, `get_tag_service`, `get_current_user` trong `router.py` đang để placeholder trả `501 Not Implemented`.
   * **Việc cần làm sau khi có:** Thay các dependency placeholder trong `router.py` bằng dependency thật từ `app.auth` và `app.core`.

### C. Thiếu dịch vụ Thông báo & Đăng ký (Phụ trách: module `notifications/` và `registrations/`)

3. **Chưa tích hợp được `NotificationService.record_outcome` thật khi hủy sự kiện (`N4`):**
   * **Thiếu:** `app/notifications/service.py` với phương thức `record_outcome(...)` ghi vào `notification_messages` & `notifications` trong cùng transaction (không tự commit theo PA3 ADR-002).
   * **Việc cần làm sau khi có:** Tiêm `NotificationService` thật vào `EventService` trong `get_event_service`.
4. **Chưa tích hợp được logic đọc/chuyển trạng thái `participations` & `participation_changes`:**
   * **Thiếu:** Schema/model hoặc service công khai từ `app/registrations` để đọc `registered_count`, `my_participation`, và chuyển `Registered`/`PendingConfirmation` → `CancelledByOrganizer` kèm ghi `participation_changes`.

### D. Thiếu Entrypoint & Script Seed (`back-end/app/main.py`)

5. **Chưa gắn `events.router` vào ứng dụng FastAPI chính và chưa nối script seed 10 tag mặc định:**
   * **Thiếu:** `back-end/app/main.py` (khởi tạo `FastAPI()`, cấu hình CORS, include các router) và script khởi tạo dữ liệu seed khi startup/CLI.
   * **Việc cần làm sau khi có:** Gọi `app.include_router(events_router)` trong `main.py` và chạy `TagService.seed_default_tags()` trong script seed DB.

### E. Kiểm thử, Tích hợp FE & Triển khai (Bước 4 & Bước 5 trong `Plan.md`)

6. **Kiểm thử tự động (`pytest`, `mypy`, `ruff`):**
   * **Thiếu:** Môi trường cài đặt `pytest`, `mypy`, `ruff`, `fastapi`, `pydantic`, `sqlalchemy` (chưa có `pyproject.toml` / `requirements.txt` trong `back-end/`) và DB test PostgreSQL.
   * **Việc cần làm sau khi có:** Phối hợp Phạm Nhựt Anh viết unit test & integration test cho F02/F03/FR-52 (lọc `AND`, phân trang 10/trang, stale version `409`, `PublishedRevision`, hủy tại mốc `S - 24h`, idempotency `N4`, Former Organizer read-only, tải nhẹ `P95 <= 1s`).
7. **Tích hợp Front-end (`SCR-03`, `SCR-04`, `SCR-08`, `SCR-09`, `G-03`):**
   * **Thiếu:** API chạy thật kết nối DB để phối hợp Hoàng Anh Quân ghép giao diện.
8. **Triển khai Cloud & Bàn giao (Tuần 10 — `WP 1.5.8`):**
   * Deploy FE (Vercel), BE (Render), DB (Neon), cấu hình external cron cho `PriorityReleaseTask`, seed tài khoản test và quay video demo.
