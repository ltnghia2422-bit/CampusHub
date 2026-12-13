# Plan_v3 — Tổng hợp hiện trạng, Quy tắc & Kế hoạch còn lại (`back-end/app/events`)

- **Thành viên phụ trách:** Lưu Trọng Nghĩa (`24127463`) — Team Lead & Back-end Developer
- **Phạm vi:** **F02** (Khám phá sự kiện), **F03** (Quản lý sự kiện), **FR-52** (Danh mục & duyệt Tag)
- **Cập nhật:** 2026-12-13 · **Tham chiếu:** `AGENTS.md`, `docs/STATUS.md`, `table.md`, `test_case.md`

---

## 1. Hiện trạng thực tế trên repo

- **Nền tảng đã có sẵn:**
  - `back-end/app/core/`: `clock.py`, `config.py`, `database.py`, `errors.py` (`AppError`), `passwords.py`, `store.py` (`transaction`), `tokens.py`.
  - `back-end/app/models/`: ORM model cho 6 bảng `events` (`events.py`), `identity.py`, `participation.py` cùng 5 index trọng yếu (`ix_events_public_start`, `ix_events_owner`, `ix_event_tags_tag`, `uq_event_reviews_open`, `uq_tags_normalized_name`).
  - `back-end/app/main.py`: đã gọi `register_error_handlers(application)` và `include_router(events_router)`.
- **Module `back-end/app/events/` đã hoàn thành:**
  - `schemas.py`: Pydantic v2 DTOs, `StrEnum`, `allowed_actions` (`EventDetailResponse`), tách `#tag` trong `EventFilter`, `EventSortBy`, `TagSortBy`.
  - `service.py` & `tags.py`: 8 nghiệp vụ `EventService` (cutoff `24h <= S - C <= 168h`, mặc định `S - 72h` ở service vì DB không đặt default; hủy sự kiện `t <= S - 24h` idempotent + `N4`; `PublishedRevision` có phát hiện no-op), `TagService` (10 `DEFAULT_TAGS`, CRUD tag cho Admin, đề xuất/duyệt tag kèm hook thông báo). `EventError` & `TagError` đã kế thừa `app.core.errors.AppError`.
  - `router.py`: 15 endpoint REST API cho F02, F03, FR-52 (bao gồm Admin CRUD tag và `q`/`sort_by`).
  - Đã sửa sạch lỗi CI (`ruff check`, `ruff format`, gỡ `__pycache__` khỏi git).
- **Quyết định thiết kế đã chốt (`#101`):**
  - Giữ tên hàm `EventService.cancel_event` và quy ước `snake_case` hiện có cho `events/` (chờ chốt chuẩn chung toàn API tại `#110`).
  - Các phần phụ thuộc thành viên khác đã được chuyển sang theo dõi bằng GitHub Issues: **#108** (`@ntnghia1612`), **#109** (`@AnhPham2710apg`), **#110** (FE & Lead), **#111** (`@TruongSn`).

---

## 2. Các việc còn lại trong phạm vi `back-end/app/events/`

1. **Triển khai `back-end/app/events/repository.py` (SQLAlchemy):**
   - Hiện thực `SqlAlchemyEventRepository` (`EventRepositoryProtocol`) và `SqlAlchemyTagRepository` (`TagRepositoryProtocol`) dùng `app/models/events.py`, `identity.py`, `participation.py`.
   - Bắt buộc dùng `SELECT ... FOR UPDATE` cho `get_event_for_update` (phục vụ `TC-106`) và `get_tag_request_for_update`.
   - Hiện thực đầy đủ các hàm bổ sung: `get_tag_by_id`, `update_tag`, `delete_tag`, `list_admin_user_ids`; lọc `q`, `tag_ids` (AND), `filter_params.tag_names` (`#tag`) và `filter_params.sort_by` trong `discover_published`.
   - Lưu ý DB: khi `DELETE /api/admin/tags/{tag_id}`, đảm bảo không lỗi khóa ngoại với `event_tags`, `review_tags`, `tag_requests.approved_tag_id` (đã mở `#111`).
2. **Viết Unit Tests & Integration Tests cho `events/`:**
   - Tạo `back-end/tests/unit/test_events_service.py` và `back-end/tests/unit/test_tags_service.py` (dùng in-memory fake repository + `FixedClock`).
   - Kiểm thử đủ: lọc `AND`, phân trang cố định 10/trang, ngày ngược, cutoff `24h <= S - C <= 168h`, `PublishedRevision` no-op/open-revision/stale version `409`, `cancel_event` tại đúng `S - 24h` + idempotency `N4`, `allowed_actions`, Former Organizer read-only, Admin CRUD tag + `#tag` filter, tải nhẹ `GET /api/events` đạt `P95 <= 1s` với 100–200 sự kiện mẫu.
   - Chạy đầy đủ lệnh kiểm chứng (`AGENTS.md §7`): `ruff check .`, `ruff format --check .`, `mypy app`, `pytest`.
3. **Nối Dependency thật trong `events/router.py` & Script Seed:**
   - Sau khi `#111` (`auth/`) và `#108` (`notifications/`) hoàn tất: thay `get_event_service`, `get_tag_service`, `get_current_user`, `get_optional_user` bằng dependency thật; bỏ `_raise_http` để `AppError` đi thẳng qua `register_error_handlers`.
   - Sau khi `#109` (`registrations/`) hoàn tất: chuyển bước hủy `participations` trong `cancel_event` sang gọi service công khai dùng chung `tx` (`core/store.py`).
   - Gắn `TagService.seed_default_tags()` vào script seed DB.
4. **Cải tiến nhỏ & Bàn giao (Tuần 10 — `WP 1.5.8`):**
   - Hỗ trợ tìm `#tag` nhiều từ (vd: `Study Abroad`); trả số lượng sự kiện đang gắn tag trước khi Admin xóa; đồng bộ đơn `Pending` khi Admin tạo/sửa tag trùng tên.
   - Seed tài khoản test, phối hợp kiểm tra cấu hình cron 5 phút cho `PriorityReleaseTask` và bàn giao demo/PA5 (theo quyết định deploy trong `docs/STATUS.md`).
