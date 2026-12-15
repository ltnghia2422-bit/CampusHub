# Trạng thái dự án

## F04/F05 · 14/12/2026

Chuỗi #112–118 và tài liệu #103 đã vào main. Lead xác nhận [điểm gọi hủy](https://github.com/ltnghia2422-bit/CampusHub/issues/109#issuecomment-7690480441) và [allowed_actions](https://github.com/ltnghia2422-bit/CampusHub/issues/110#issuecomment-7690482232).

Nhánh tích hợp #109 bổ sung EventCancellationRepository và CancellationDependencies. Truyền cùng store, repository hủy và RegistrationService vào EventService. NotificationService.record_outcome phía Events cần nhận Tx làm đối số đầu tiên và chỉ ghi N4 trong giao dịch đó. Không tự commit. Chưa nối router thật, chờ #108 và #111. Chuẩn tên trường chờ FE xác nhận.

## F04/F05 · 12/12/2026

[Bản đề xuất đăng ký và quản lý người tham gia](design/F04-F05-SPEC.md) được theo dõi tại #102. Nhóm cần chốt hợp đồng thông báo (#99), migration (#100) và API, nhánh tích hợp cùng quy tắc phối hợp Events (#101).

## F04/F05 · 15/12/2026

[#122](https://github.com/ltnghia2422-bit/CampusHub/issues/122) · Thêm kiểm thử hồi quy Registrations cho thay đổi trạng thái và MSSV giữa các request, khóa thông báo qua chu kỳ đăng ký và xử lý FIFO. Dùng PostgreSQL thật cùng fixture Identity và Notices của repo. Vẫn cần chạy tích hợp với #108 và #111 sau khi các service sẵn sàng.

## Ghi nhận ngày 05/12/2026

**Giai đoạn:** Phase 0, nền tảng repo (chờ nghiệm thu cổng G0)
**Cập nhật:** 2026-12-05 · số liệu sống: `python scripts/status.py`

## CH-801 · 15/12/2026

[#124](https://github.com/ltnghia2422-bit/CampusHub/issues/124) · Kiểm thử đồng thời qua HTTP cho ghế cuối, yêu cầu lặp và rút Pending khi release. Mỗi cấu hình chạy ba lượt trên PostgreSQL 15. Còn chờ Auth, Notifications và luồng duyệt F07 để nghiệm thu đầy đủ TC-89.

## Milestone
M0 đang làm; M1–M5 chưa bắt đầu.

## Đang chờ
- PR #80 (Phase 0) chờ người khác duyệt và merge.
- Team Lead (admin): ruleset cho `main`, secret scanning/push protection (CH-005).
- `docker compose up` chưa chạy thử (máy làm Phase 0 hết chỗ ổ C).
- Nhập Jira (P0-09). Bản PA4 đã viết chưa có trong `docs/`.
- Quyết định không deploy cloud (ghi trong `01-danh-sach-issue.md`, chưa commit) cần đi qua change request.

## Bước tiếp theo (sau G0)
CH-006 (PR #81) và CH-007a đang chờ review → CH-007b; CH-011 (hợp đồng API) làm song song.
CH-006 được làm trước khi G0 đạt theo yêu cầu của Sơn (nhánh chồng lên PR #80).

## Bàn giao
Xem comment trên #3 và #78. Chưa bắt đầu issue sản phẩm nào.

## Truy vết PA5 · 14/12/2026

[#120](https://github.com/ltnghia2422-bit/CampusHub/issues/120) · Đã sửa cách nhận diện mã FR trong `scripts/trace.py` và sinh lại [bảng truy vết](traceability.md). Đã loại 18 liên kết nhầm do mã NFR trên 12 dòng. Cả 53 FR Must vẫn có issue trong backlog.

## Events · 15/12/2026 · #139

Sửa bộ lọc available cho UC-04 trên back-end-events. Kiểm tra mặc định, hết chỗ, hủy lặp, đăng ký lại và xử lý pending trên PostgreSQL riêng. 6 unit test Events và 3 ca tích hợp tập trung đạt. Chưa nghiệm thu đầy đủ TC-09/11. Chờ Lead review.
