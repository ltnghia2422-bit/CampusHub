# Kế hoạch giai đoạn code: bản đồ và nguồn

Bản kế hoạch gốc ngày 2026-12-05 nằm trong lịch sử Git. File này được rút gọn trong #97 để không lặp quy trình. Việc rút gọn không phê duyệt lại phạm vi, tiến độ hoặc các đề xuất cũ.

## Phạm vi và mốc

CampusHub dùng Waterfall có phase gate PA1–PA5, MVP F01–F07. Bảng Kanban dùng theo dõi công việc, không phải Scrum. [Backlog](01-danh-sach-issue.md) có 70 CH; Phase 0 thêm chín P0. GitHub được đọc ngày 2026-12-06 có 79 issue trước khi tạo #97 và sáu milestone, chưa có hạn trong milestone.

| Mốc | Mục tiêu kế hoạch | Điều kiện đối chiếu |
|---|---|---|
| M0 | Nền tảng, DB, hợp đồng API, app shell | AC các issue; tách G0 khỏi nghiệm thu toàn M0 |
| M1 | Danh tính và lát cắt tạo → duyệt sự kiện | Yêu cầu PA2, thiết kế PA3 và TC PA4 liên quan |
| M2 | Khám phá, đăng ký, danh sách tham gia | AC và kiểm thử quyền/sức chứa |
| M3 | Thông báo, vòng đời, giải phóng ưu tiên | Giữ nghiệp vụ, giao dịch và thời gian theo PA2/PA3 |
| M4 | Kiểm thử, hiệu năng, bảo mật, khả năng tiếp cận | Lấy tiêu chí từ PA4 đã nộp khi có bản, không lấy con số gợi ý làm baseline |
| M5 | Demo và PA5 | Cách demo local khác cloud baseline còn chờ xử lý |

Không tự gán ngày hạn hoặc tuần hiện tại từ lịch tương đối. Team Lead xác nhận lịch và cổng nghiệm thu theo PA1, gồm chuẩn bị bài nộp trước hạn ít nhất 48 giờ để peer review. Báo cáo tuần theo PA1 §6.3.

## Đọc ở đâu

| Nội dung từng lặp trong kế hoạch | Nguồn chính thức hiện nay |
|---|---|
| Yêu cầu, quy tắc nghiệp vụ, mã UC | PA2, đặc biệt tiêu đề §7 |
| Kiến trúc, component, bảng, màn hình | PA3 và [ARCHITECTURE](../../ARCHITECTURE.md) |
| Nhánh, commit, PR, cổng duyệt | [workflow](../../process/issue-workflow.md) |
| Ready, Done, review | [DoR/DoD](../../process/definition-of-ready-done.md), [review](../../process/review.md) |
| Lệnh cài và test | [SETUP](../../SETUP.md), [TESTING](../../TESTING.md) |
| Jira, trạng thái, link chéo | [START-HERE](../../START-HERE.md), [hướng dẫn nhập](../../../scripts/import/README.md) |
| Tình trạng thực tế | [STATUS](../../STATUS.md), GitHub/Jira trực tiếp |
| Sai khác và quyết định cần nhóm | [DEVIATIONS](../../DEVIATIONS.md), [change request](../../process/change-request.md) |

## Những ghi nhận cần giữ

Nhóm từng ghi chọn mirror Jira 1:1, Kanban, giờ ước lượng và M0–M5. Việc gắn Fix version so với labels, nhập đủ Task và tích hợp GitHub for Jira **chưa kiểm trực tiếp**. Không đặt thêm cột Testing hoặc loại Bug theo đề xuất cũ; bản hướng dẫn nhập ghi Task nhãn defect.

Phân công F04/F05, việc backend hỗ trợ màn hình, bỏ cloud và trạng thái ADR còn cần Team Lead xác nhận bằng chứng tương ứng. Không dùng chữ “đã chốt” trong bản lịch sử thay hồ sơ phê duyệt.

Nguồn chi tiết/lịch sử: [mục lục kế hoạch](README.md), [đề xuất Phase 0](03-de-xuat-nen-tang-phase0.md). Cổng G0 vẫn theo §9 đề xuất và bằng chứng nghiệm thu, không tự thông qua trong phiên tài liệu này.
