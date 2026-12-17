# CampusHub · Bàn giao API đăng ký cho frontend

[OpenAPI 3.1](F04-F05-openapi.json) · Đề xuất CH-011 cho Hoàng Anh Quân · SCR-04/05/06/10

Bốn route Registrations và bốn route F08 dùng chung Auth của #141. Gửi `Authorization: Bearer <token>` qua HTTP client theo #142. Không gửi userId, MSSV hoặc giờ máy khách để xác định người đăng ký. Tên trường JSON dùng camelCase.

Trên nhánh tích hợp, cấu hình DATABASE_URL và JWT_SECRET theo backend. Đọc lịch sử, danh sách, thống kê và điểm danh dùng IdentityService thật. Khi chưa có NotificationService #108, đăng ký và hủy trả 503 cho người đã xác thực trước khi ghi dữ liệu. Các ví dụ thành công bên dưới giả định đã nối provider. Bộ lập lịch nội bộ vẫn dùng X-Scheduler-Secret.

## SCR-04 và SCR-05 · Đăng ký

Gửi `POST /api/registrations/events/12` với body trống hoặc `{}`. Mã 200 trả trạng thái hiện tại của chính người gọi. Khi gọi lại với cặp đang Registered hoặc PendingConfirmation, dùng kết quả trả về để cập nhật UI.

```json
{
  "eventId": 12,
  "cycleNo": 1,
  "status": "PendingConfirmation",
  "requestedAt": "2030-01-10T09:00:00+07:00",
  "changedAt": "2030-01-10T09:00:00+07:00",
  "remainingSeats": 1
}
```

PendingConfirmation chưa giữ chỗ. Registered đã có chỗ. RejectedFull là yêu cầu từng được nhận nhưng đã hết chỗ khi xét. Sau mốc release, đọc trạng thái trả về sau xử lý FIFO. Nếu mất phản hồi, tải lại trạng thái trước khi thông báo thành công. Đọc lại `GET /api/events/{event_id}` để lấy trạng thái cá nhân và hành động hiện tại sau khi Events nối dependency.

### SCR-04 · Quy tắc đã xác nhận ngày 14/12

Theo [phản hồi của Lead tại #110](https://github.com/ltnghia2422-bit/CampusHub/issues/110#issuecomment-7690482232), dùng `allowed_actions` từ Event Details để chọn nút hiển thị. Backend vẫn kiểm tra lại khi thực hiện thao tác.

| Giá trị          | Điều kiện phía Events                                                                  | Thao tác                        |
| ---------------- | -------------------------------------------------------------------------------------- | ------------------------------- |
| register         | Published, trước cutoff, còn chỗ, chưa có cặp hoặc cặp đã CancelledByUser/RejectedFull | POST đăng ký                    |
| withdraw_pending | Published và PendingConfirmation chưa xử lý, kể cả sau cutoff                          | POST hủy với expectedCycle      |
| cancel           | Published và Registered trước cutoff                                                   | POST hủy với expectedCycle      |
| Danh sách rỗng   | Khách hoặc không còn hành động phù hợp                                                 | Không hiện nút thao tác đăng ký |

Khi xuất phát từ SCR-04, lấy `my_participation.cycle_no` của Events làm `expectedCycle`. Khi xuất phát từ SCR-06, dùng `cycleNo` của Registrations. Không tự đoán cycle nếu thiếu dữ liệu. `remaining_seats` ở Events tương ứng `remainingSeats` ở Registrations. [Export roster ngoài MVP](https://github.com/ltnghia2422-bit/CampusHub/issues/101#issuecomment-7690484062).

## SCR-04 và SCR-06 · Hủy hoặc rút

Gửi `POST /api/registrations/events/12/cancel` với `{"expectedCycle":1}`, lấy từ cycleNo vừa đọc. Mã 200 trả cùng cấu trúc với trạng thái CancelledByUser. Registered chỉ hủy trước cutoff. Pending chưa xử lý vẫn có thể rút sau cutoff. Khi nhận stale_cycle, tải lại và để người dùng xác nhận lại.

## SCR-06 · Đăng ký của tôi

`GET /api/registrations/me?page=1` dành cho Active có MSSV hiện tại, kể cả Organizer. Mỗi item có thông tin sự kiện, trạng thái hiện tại và history theo changeNo tăng dần xuyên các cycle. Khi CancelledByOrganizer, hiển thị cancellationReason và cancelledAt nếu có. Người thiếu MSSV xem yêu cầu riêng tại SCR-04.

## SCR-10 · Danh sách tham gia

`GET /api/registrations/events/12/registrants?q=Test%20STU-04&status=Registered&page=1` chỉ dành cho Organizer đang sở hữu sự kiện. q khớp chính xác tên hoặc MSSV sau khi bỏ khoảng trắng hai đầu. Điều kiện status áp dụng đồng thời. Hiển thị N/A nếu mssv là null. Sắp theo requestedAt mới nhất.

Hai API danh sách đều trả items, page, pageSize và total. Trang bắt đầu từ 1, mỗi trang 10 dòng. Ở SCR-10, total áp dụng bộ lọc, summary luôn tính toàn sự kiện.

```json
{
  "items": [],
  "page": 1,
  "pageSize": 10,
  "total": 0,
  "summary": {
    "capacity": 5,
    "registered": 2,
    "pending": 1,
    "cancelledByUser": 1,
    "cancelledByOrganizer": 0,
    "rejectedFull": 1
  }
}
```

## Xử lý lỗi và các điểm cần xác nhận

Đọc error.code và error.message từ envelope chung. Ví dụ `{"error":{"code":"event_full","message":"Event Full"}}`.

| HTTP | Xử lý đề xuất                                                                           |
| ---- | --------------------------------------------------------------------------------------- |
| 401  | not_authenticated hoặc invalid_token. Yêu cầu đăng nhập lại, không tự gửi lại lệnh ghi. |
| 403  | account_disabled hoặc forbidden. Báo tài khoản bị khóa hoặc không đủ quyền.             |
| 404  | Tài nguyên không còn khả dụng                                                           |
| 409  | Phân biệt event_full, registration_closed, event_cancelled và stale_cycle               |
| 422  | Xem error.fields và kiểm tra đầu vào                                                    |
| 503  | Tích hợp chưa sẵn sàng, không hiển thị đăng ký thành công                               |

Nhờ FE và Lead xác nhận chuẩn tên trường, expectedCycle, tìm chính xác và phân trang 10 dòng. Đây là tài liệu phối hợp, chưa phải xác nhận nghiệm thu CH-011.
