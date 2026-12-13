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
