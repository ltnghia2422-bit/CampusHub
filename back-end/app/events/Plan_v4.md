# Plan_v4 — Kế hoạch còn lại (`back-end/app/events`)

- **Thành viên phụ trách:** Lưu Trọng Nghĩa (`24127463`) — Team Lead & Back-end Developer
- **Phạm vi:** **F02** (Khám phá sự kiện), **F03** (Quản lý sự kiện), **FR-52** (Danh mục & duyệt Tag)
- **Cập nhật:** 2026-12-20 · **Nhánh làm việc:** `back-end-events`

---

## 1. Đã hoàn thành từ `Plan_v3`

- `repository.py`: Đã triển khai `SqlAlchemyEventRepository`, `SqlAlchemyTagRepository`, `EventCancellationRepository` (`SELECT ... FOR UPDATE`, lọc `AND`, `#tag`, `sort_by`, phân trang 10/trang).
- `service.py` & `tags.py`: Đã chuẩn hóa `@property` chỉ đọc trên `PrincipalProtocol` và `EventPrincipalProtocol` để khớp `EventPrincipal` (`auth/adapters.py`).
- `router.py`: Đã thay toàn bộ placeholder `501` bằng dependency thật (`auth`, `notifications`, `registrations`, `SqlAlchemyEventRepository`, `SqlAlchemyTagRepository`) và bỏ `_raise_http` để `AppError` đi thẳng qua `register_error_handlers`.
- Unit tests: Đã có `tests/unit/test_events_service.py` và `tests/unit/test_tags_service.py`.

---

## 2. Các việc còn lại

1. **Mở PR ghép `back-end-events` vào `main` & xác minh CI PostgreSQL 15:**
   - Chạy đầy đủ `ruff check .`, `ruff format --check .`, `mypy app`, `pytest` (unit + integration) trên CI GitHub Actions PostgreSQL 15.
   - Bổ sung integration test cho `events` (nếu cần) và phối hợp `@AnhPham2710apg` (`#109`, kiểm thử 5 ca `N4` qua HTTP) + `@TruongSn` (`#60` CH-802 giai đoạn 2) + `@haquan2434-droid` (`#110`, `SCR-03`/`SCR-04`).
2. **Gắn `TagService.seed_default_tags()` vào script seed (`CH-010`):**
   - Nối `SqlAlchemyTagRepository` + `TagService.seed_default_tags()` vào script seed DB sau khi merge `back-end-events` vào `main`.
3. **Cải tiến nhỏ (nếu còn thời gian trước bàn giao PA5):**
   - Hỗ trợ tìm `#tag` nhiều từ (vd: `Study Abroad`).
   - Trả số lượng sự kiện đang gắn tag trước khi Admin xóa.
   - Đồng bộ đơn `Pending` khi Admin tạo/sửa tag trùng tên.
