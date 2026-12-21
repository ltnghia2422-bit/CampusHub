# CH-803 • Kiểm thử trình duyệt cho đăng ký sự kiện

Runner dùng pytest để tạo sự kiện trong PostgreSQL 15, khởi động FastAPI trên cổng loopback ngẫu nhiên và phục vụ bản build Vite cùng origin. Mỗi ca mở một trình duyệt độc lập. Người dùng đăng nhập qua UI và kiểm tra thông tin SCR-04. Playwright bấm Register, xác nhận hủy hoặc rút, kiểm tra thông báo và số ghế trên SCR-05 rồi quay lại SCR-04. Đối chiếu API lịch sử với giao diện /registrations (SCR-06). Kiểm tra liên kết sự kiện, trạng thái, thứ tự thay đổi theo chu kỳ, quyền quản lý, trường hợp trống và khi chưa có MSSV. Mỗi lượt lưu ảnh SCR-06 và số hàng trong JSON. Sau đó pytest kiểm tra trạng thái đã lưu.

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

Mỗi trình duyệt chạy ở 1366×768 và 360×800. Đối chiếu bảy tình huống cho từng kích thước.

| Mã | Kiểm tra |
| --- | --- |
| join | Đăng ký Student, còn 0 ghế, có quyền hủy, có một thay đổi |
| pending | User chưa có MSSV chờ xác nhận, không chiếm ghế, lịch sử Student trả 403 |
| full | SCR-04 ẩn Register khi đã đầy. Gọi riêng API để xác nhận 409 event_full, không tạo lịch sử |
| cancel | Hủy trước C trả ghế, thứ tự Registered rồi CancelledByUser |
| withdraw | Rút Pending sau C, không hoàn thêm ghế |
| TC32-P1 | Mất phản hồi khi đăng ký. Sau tải lại, Registered chiếm một ghế, có một N1 |
| TC32-P2 | Mất phản hồi khi hủy ở chu kỳ 1. Sau tải lại, CancelledByUser trả lại ghế, có thêm một N2 |

## TC-32 • Khôi phục sau khi mất phản hồi

Từ back-end, dùng `python -m pytest ../qa/ch803/browser.py -k TC_32 -W error -q` với môi trường ở trên. Chọn Chromium và Firefox để chạy 8 lượt riêng hoặc 28 lượt khi chạy cả bộ. Chrome, Edge và Firefox cho 12 lượt riêng hoặc 42 lượt cả bộ.

Mỗi lượt tạo một sự kiện Published độc lập có 3 ghế. Đồng hồ ứng dụng cách hạn đóng đăng ký 1 giây. P2 chuẩn bị một đăng ký trước khi bắt đầu đếm. Playwright chuyển POST đến máy chủ, xác minh mã 200 và chu kỳ rồi ngắt phản hồi. Runner kiểm tra số POST, lỗi mạng, trạng thái sau tải lại, số ghế và lịch sử. Pytest đối chiếu cặp tham gia, thứ tự chuyển trạng thái và người nhận N1/N2 trên PostgreSQL.

Khi mất phản hồi, ứng dụng ở lại SCR-04 và tự đọc lại chi tiết. Runner kiểm tra cảnh báo, trạng thái và hành động tiếp theo trước khi tải lại trang. Lưu ảnh vùng đăng ký hoặc kết quả cùng log JSON trong results. P2 tạo đăng ký bằng UI trước khi theo dõi POST hủy.

PA4 trang 121 xác định TC-32 là Hybrid. Đánh giá thêm độ rõ của cảnh báo, cách phân biệt Pending với Registered và từ chối, cách kiểm tra lại trước khi thử lại. Ghi rõ trình duyệt, SHA và thời gian. Kết quả tự động chưa chứng minh việc kiểm tra lại bằng nút riêng hoặc lịch sử trên SCR-06.
