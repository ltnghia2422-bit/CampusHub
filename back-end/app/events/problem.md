# Danh sách các phần còn thiếu & Lưu ý (`back-end/app/events`)

## 1. Lưu ý Database & Nghiệp vụ
- Cutoff 24–168h có CHECK ở DB; không có default 72h ở DB, service tự đặt (`S - 72h`).
- Khi Admin xóa tag (`DELETE /api/admin/tags/{tag_id}`): cần cấu hình ràng buộc khóa ngoại ở DB (`event_tags`, `review_tags` dùng `ON DELETE CASCADE`; `tag_requests.approved_tag_id` dùng `ON DELETE SET NULL`) để tránh lỗi khóa ngoại khi xóa tag đang được gắn vào sự kiện hoặc đơn đề xuất cũ.

## 2. Phần Front-end còn thiếu (chưa triển khai — không đụng ở phạm vi BE)
- **Màn hình Admin quản lý Tag & Đơn xin tạo Tag (Admin Dashboard / Tag Management Screen):**
  - Giao diện xem danh sách tag hiện có (kèm ô tìm kiếm hỗ trợ `#tag` và dropdown sắp xếp `sort_by`).
  - Form/Modal **Thêm tag mới** (`POST /api/admin/tags`), **Sửa tên tag** (`PUT /api/admin/tags/{tag_id}`), **Xóa tag** có hộp thoại xác nhận (`DELETE /api/admin/tags/{tag_id}`).
  - **Khu vực thông báo (Notification badge / bell)** trên trang chủ Admin khi có Organizer gửi đơn xin tạo tag mới.
  - Danh sách đơn xin phép (`GET /api/admin/tag-requests?status=Pending`) kèm nút **Approve / Deny** và ô nhập ghi chú quyết định bắt buộc (`decision_note`) gọi `POST /api/admin/tag-requests/{request_id}/decision`.
- **Màn hình Organizer đề xuất Tag:**
  - Nút/Form "Đề xuất tag mới" (`POST /api/organizer/tag-requests`) ngay trong luồng tạo/sửa sự kiện và hiển thị thông báo khi Admin duyệt/từ chối.
- **Màn hình Khám phá Sự kiện (`SCR-03`) — Tìm kiếm, Lọc & Sắp xếp:**
  - **Quy ước tìm kiếm `#tags`:** Ô tìm kiếm hỗ trợ người dùng gõ `#tag` (ví dụ `#DRL #Workshop AI`), nên có dropdown gợi ý tag (autocomplete từ `GET /api/tags?q=...`) khi người dùng gõ ký tự `#`.
  - **Quy ước lọc:** Danh sách tag hiển thị dạng **các ô để tick (checkboxes)** cho phép chọn nhiều tag cùng lúc, truyền qua query `tag_ids` lên `GET /api/events` (lọc theo điều kiện `AND`).
  - **Sắp xếp (Sort):** Dropdown chọn thứ tự hiển thị (`starts_at_asc`, `starts_at_desc`, `created_at_desc`, `remaining_seats_desc`) truyền qua query `sort_by`.

## 3. Phần Back-end phụ thuộc các module khác (chưa nối được)
- **Repository SQLAlchemy (`repository.py`):**
  - Cần hiện thực `get_tag_by_id`, `update_tag`, `delete_tag`, `list_admin_user_ids` cho `TagRepositoryProtocol`.
  - Cần hiện thực xử lý `filter_params.tag_names` (lọc theo `#tag` tách từ `q`) và `filter_params.sort_by` trong `EventRepositoryProtocol.discover_published(...)`.
- **Module Thông báo (`app/notifications/`):**
  - Cần hiện thực `TagNotificationServiceProtocol.record_tag_notification(...)` (hoặc mở rộng `NotificationService` chung) để lưu thông báo vào bảng `notifications` trong cùng transaction khi Organizer tạo đơn xin tag và khi Admin duyệt/từ chối.
- **Module Xác thực (`app/auth/`) & Dependency Wiring (`router.py`):**
  - Thay các dependency placeholder (`get_event_service`, `get_tag_service`, `get_current_user`) đang trả `501 Not Implemented` bằng dependency thật.
