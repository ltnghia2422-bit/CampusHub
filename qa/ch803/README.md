# CH-803 • Kiểm thử trình duyệt cho đăng ký sự kiện

Runner dùng pytest để tạo sự kiện trong PostgreSQL 15, khởi động FastAPI trên cổng loopback ngẫu nhiên và phục vụ bản build Vite cùng origin. Mỗi ca mở một trình duyệt độc lập. Người dùng đăng nhập qua UI và kiểm tra thông tin SCR-04. Các thao tác ghi và đọc lịch sử gọi API trong trang. Sau đó pytest kiểm tra trạng thái đã lưu.

## Chạy thử

Dùng Python 3.12, Node 22 và một PostgreSQL riêng. Tạo trước DB trống tên `qa_ch803_test` trên 127.0.0.1 bằng tài khoản chỉ có quyền trên DB thử. Đặt `TEST_DATABASE_URL` dạng `postgresql+psycopg://<user>:<password>@127.0.0.1:<port>/qa_ch803_test` trong phiên chạy. Fixture nâng schema rồi hạ về base. Không dùng chung DB với ứng dụng, không chạy song song nhiều runner trên một DB.

Từ thư mục gốc, kích hoạt môi trường Python rồi chạy các lệnh sau.

```sh
python -m pip install -e "./back-end[dev]"
npm --prefix front-end ci
npm --prefix front-end run build
cd qa/ch803
npm ci
npx playwright install chromium firefox
```

Đặt `QA_CHANNELS=chromium,firefox` để chạy cấu hình CI. Với PowerShell dùng `$env:QA_CHANNELS='chromium,firefox'`. Chạy `npm test` từ thư mục này. Biến mặc định chọn chrome,msedge,firefox cho PA4, yêu cầu Chrome và Edge cài sẵn. Dùng Firefox do Playwright cài. GitHub Actions kích hoạt khi có PR liên quan hoặc khi chạy thủ công trên nhánh có workflow. Báo cáo JUnit và JSON trong results được lưu 7 ngày trên CI.

## Phạm vi

Mỗi trình duyệt chạy ở 1366×768 và 360×800. Đối chiếu sáu tình huống cho từng kích thước.

| Mã | Kiểm tra |
| --- | --- |
| join | Đăng ký Student, còn 0 ghế, có quyền hủy, có một thay đổi |
| pending | User chưa có MSSV chờ xác nhận, không chiếm ghế, lịch sử Student trả 403 |
| full | HTTP 409 event_full, không tạo lịch sử |
| cancel | Hủy trước C trả ghế, thứ tự Registered rồi CancelledByUser |
| withdraw | Rút Pending sau C, không hoàn thêm ghế |
| lost | TC-32. Chuyển POST đến máy chủ, xác nhận đã ghi rồi ngắt phản hồi. Tải lại để xác minh Registered và lịch sử chỉ có một thay đổi |

TC-32 chỉ kiểm tra nhánh mất phản hồi khi đăng ký thành công. Cần đối chiếu thủ công phản hồi UI và các nhánh khác theo PA4. Không dùng kết quả này làm nghiệm thu SCR-05/06 hoặc thay thế ma trận trình duyệt PA4.
