# Kiến trúc: bản đồ cài đặt

Thiết kế chính thức ở [PA3](PA3-SoftwareDesign.docx.pdf): §3 kiến trúc/ADR, §4 đối tượng, §5 dữ liệu, §6 màn hình. Yêu cầu ở [PA2](PA2-SoftwareRequirementsSpecification.pdf), đặc biệt tiêu đề UC §7. File này chỉ chỉ đường tới code, không bổ sung yêu cầu.

## Module và màn hình

| Thành phần PA3 | Vị trí | Phạm vi theo thiết kế |
|---|---|---|
| CMP-01 HTTP Interface | back-end/app/*/router.py, schemas.py; app/main.py | Nhận request, gọi service, phản hồi |
| CMP-02 Identity and Access | back-end/app/auth/ | F01 và quản trị tài khoản F07 |
| CMP-03 Events and Reviews | back-end/app/events/ | F02, F03, duyệt sự kiện F07, tag |
| CMP-04 Registration and Participants | back-end/app/registrations/ | F04, F05 |
| CMP-05 Notifications and Following | back-end/app/notifications/ | F06 và follow |
| CMP-06 Priority Release Task | back-end/app/registrations/ | Xử lý ưu tiên theo PA3, chưa cài trên main khảo sát |
| CMP-07 Persistence and Transactions | back-end/app/core/, models/, alembic/ | Cấu hình, session, giao dịch, model và migration |
| C1 Web, dùng chung | front-end/src/ui/ | Thành phần UI chung |
| C1 Web, tài khoản | front-end/src/auth/ | SCR-01, SCR-02 |
| C1 Web, sự kiện | front-end/src/events/ | SCR-03, SCR-04, SCR-08, SCR-09 |
| C1 Web, đăng ký | front-end/src/registrations/ | SCR-05, SCR-06, SCR-10 |
| C1 Web, thông báo | front-end/src/notifications/ | SCR-07 |
| C1 Web, quản trị | front-end/src/admin/ | SCR-11…14 |

Chủ việc ghi ở [Task_Asignment](../Task_Asignment.md); đây không phải căn cứ chuyển code duyệt khỏi CMP-03. Phân công và ranh giới module cần đọc cùng [DEVIATIONS](DEVIATIONS.md).

## Ranh giới và nền tảng đã có

Quy tắc kỹ thuật cho agent ở [AGENTS](../AGENTS.md), mục 5. Router → service → repository; các service phối hợp trong giao dịch chung theo PA3 ADR-002/004. Backend kiểm quyền hiện tại theo ADR-003. Dùng Clock tiêm được cho nghiệp vụ và test.

Trong core, config đọc biến môi trường, không tự nạp file .env. clock cung cấp đồng hồ thật/giả. store giữ begin/commit/rollback; mỗi thao tác ghi dùng transaction và truyền Tx cho repository/service phối hợp. errors chuẩn hóa phản hồi lỗi thành object error có code/message và fields khi có.

## Hiện trạng trên main được khảo sát

Ngày 2026-12-06, main ở `8939025`: FastAPI có /health và router khung, frontend có trang tiêu đề CampusHub. Alembic revision 0001 có năm bảng danh tính: eligible_students, users, organizer_requests, identity_actions, token_revocations. Chưa có đủ 16 bảng hoặc 14 màn hình chỉ vì thư mục đã tồn tại.

Models sự kiện và tham gia/thông báo ở PR #83/#84 còn chờ. Hợp đồng API ở Draft PR #85 chưa có trên main. Theo dõi trạng thái thay đổi ở [STATUS](STATUS.md), không dùng danh sách dự kiến như bằng chứng tính năng chạy được.

Readme từng module là lối vào bảng này. Nội dung cũ có mã UC, trạng thái và tên bảng khác PA; đã gộp về bản đồ này để không duy trì nhiều bản đặc tả.

Cài/chạy: [SETUP](SETUP.md). Kiểm chứng: [TESTING](TESTING.md). Kế hoạch cloud và tác vụ định kỳ vẫn có trong PA3; phạm vi hướng dẫn local và thủ tục thay đổi nằm ở DEVIATIONS.
