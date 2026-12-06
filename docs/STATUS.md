# Trạng thái dự án

**Giai đoạn:** Phase 0 và một phần M0 đã vào main; G0 chưa nghiệm thu.

**Cập nhật:** 2026-12-06. Số liệu sống: `python scripts/status.py`, cần gh và mạng.

## Đã xác minh

PR #80, #81, #82 đã merge; main khảo sát ở `8939025`. Issue #1, #2, #4, #6, #7, #71, #73–#77 đã đóng. Có năm bảng danh tính, khung backend/frontend, chưa phải MVP hoàn chỉnh.

⚠ LỆCH PA: #80–#82 không có review của người khác, trái PA1 §6.3; comment #80 ghi phê duyệt một lần của Sơn. Xem [DEVIATIONS](DEVIATIONS.md), không coi là tiền lệ merge.

## Đang chờ

- #3: Docker engine local dừng; chưa kiểm migration online và DB test. #72: chưa kiểm nạp quy tắc bằng Claude /context.
- #5: Team Lead xác nhận ruleset main và secret scanning/push protection. Không thay cấu hình trong #97.
- #78: Sơn đối chiếu G0, Lưu xác nhận; #79: nhập Jira và khóa link chéo, chưa kiểm trực tiếp.
- #83, #84, #85 còn mở; #85 là phụ lục API cần quyết định ở §9 và Quân xác nhận. Trạng thái CI phải đọc lại ở PR mới nhất.
- #10 cần đủ tên mười tag; chỉ tìm được năm tên trong nguồn đã đọc.
- PA4 đã điền chưa có trong repo; PA5 chỉ tìm thấy mẫu ngoài repo. Bỏ cloud còn chờ hồ sơ thay đổi baseline.
- #96 đang mở, cũng sửa STATUS/AI-LOG; reviewer phối hợp để giữ cả hai lịch sử, không ghi đè.
- [#97](https://github.com/ltnghia2422-bit/CampusHub/issues/97): cập nhật tiếp [Draft PR #98](https://github.com/ltnghia2422-bit/CampusHub/pull/98) trên docs/rewrite-onboarding theo phản hồi: START-HERE có khung 10 dòng và 5 bước “Làm code bám PA”, ví dụ #3 còn mở cỡ S, kiểu merge chung chờ Team Lead chốt. Xem CI đúng commit trên PR; chưa review/merge, không nghiệm thu G0.

## Kiểm chứng #97 và bước tiếp

Backend lint/format/type đạt, pytest **21 pass, 31 skip** vì thiếu DB test; frontend năm lệnh đạt, một test pass; script tám test đạt. Hai máy chủ HTTP 200, npm ci và cài Python trong bản sao tạm đạt. Migration chỉ sinh SQL offline. Chi tiết tại [ONBOARDING-AUDIT](ONBOARDING-AUDIT.md).

Nhờ người khác kiểm README → START-HERE → SETUP trên máy sạch có PostgreSQL 15; xác nhận các điểm trong DEVIATIONS. Chỉ nhận việc sản phẩm khi phụ thuộc và gate đủ bằng chứng. Bàn giao #97 nằm trên issue, dùng [mục lục](README.md) để tiếp tục.
