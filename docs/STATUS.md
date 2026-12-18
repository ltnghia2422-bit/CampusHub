# Trạng thái dự án

## F01 + CH-010 · Đã merge · 18/12/2026 · Sơn

Lead duyệt gộp CH-101…106 và CH-010 lúc 17/12 15:59. Bảy PR đã merge vào `main` (`064a957`): [#145](https://github.com/ltnghia2422-bit/CampusHub/pull/145), [#146](https://github.com/ltnghia2422-bit/CampusHub/pull/146), [#147](https://github.com/ltnghia2422-bit/CampusHub/pull/147), [#149](https://github.com/ltnghia2422-bit/CampusHub/pull/149), [#150](https://github.com/ltnghia2422-bit/CampusHub/pull/150), [#151](https://github.com/ltnghia2422-bit/CampusHub/pull/151), [#148](https://github.com/ltnghia2422-bit/CampusHub/pull/148). Trên `main`: 652 test đạt (PostgreSQL 15), ruff, format, mypy sạch.

Lead xác nhận seed dùng `DEFAULT_TAGS` thay `TagService` ([#10](https://github.com/ltnghia2422-bit/CampusHub/issues/10)); phía Events sẽ sửa `seed_default_tags()` không tự commit. **Chưa có quyết định cho TC-80 P3d (403 hay 409) ở [#17](https://github.com/ltnghia2422-bit/CampusHub/issues/17)**; AC này chưa nghiệm thu dù issue đã đóng khi merge.

Còn chờ: CH-802 ([#60](https://github.com/ltnghia2422-bit/CampusHub/issues/60)) chờ Lead duyệt; CH-807 ([#65](https://github.com/ltnghia2422-bit/CampusHub/issues/65)) chờ #60 và CORS/cloud ([#67](https://github.com/ltnghia2422-bit/CampusHub/issues/67)); CH-604 ([#53](https://github.com/ltnghia2422-bit/CampusHub/issues/53)) chờ URL, secret và việc Registrations nối `PriorityReleaseTask`. Nâng cao: chưa có người phụ trách, đã đề xuất ở [#153](https://github.com/ltnghia2422-bit/CampusHub/issues/153).

## CH-111 · Auth dependencies · 16/12/2026

[#111](https://github.com/ltnghia2422-bit/CampusHub/issues/111) · `IdentityService`, `Principal` bất biến, dependency Bearer (bắt buộc/tùy chọn) và adapter cho Events, Registrations. Đọc lại trạng thái, MSSV, quyền và thu hồi token ở mỗi lần kiểm. Không migration (hạng mục `ON DELETE` đã được Lead chốt không làm). Chưa nối vào router: owner từng module tự thay placeholder theo `back-end/app/auth/readme.md` §5. Events cần thêm thuộc tính chỉ đọc ở hai Protocol và truyền `Tx` cho thao tác ghi. Chưa có đăng ký, đăng nhập, đăng xuất (F01).

Local trên PostgreSQL 15: 449 test đạt (372 trên `375abb5` + 77 mới), ruff, format, mypy, Alembic up/down/check sạch.

## CH-903 · Phản hồi sau merge · 15/12/2026

[Nhận xét của Sơn trên #130](https://github.com/ltnghia2422-bit/CampusHub/pull/130#issuecomment-7736513682) · N1/N2 tiếng Anh, N1 có thời điểm bắt đầu tại Asia/Ho_Chi_Minh theo PA2 trang 39. Kiểm tra lưu và retry trên PostgreSQL UTC. FR-55/56 dùng tiếng Anh theo AGENTS §5. #99, #108 và #111 vẫn cần xác nhận hợp đồng và provider thật. 422 ca trên bản ghép cũ gồm fixture và mô phỏng, không phải kết quả của main.

## CH-129 · 15/12/2026

Mở rộng sau MVP. Trang /organizer/events/:eventId/attendance, GET /api/events/{event_id}/attendance và PATCH /api/events/{event_id}/participants/{user_id}/attendance. Chỉ chủ sự kiện Published và Registered, có expectedCycle. Bộ lọc và số liệu toàn sự kiện, tỷ lệ null khi chưa có điểm danh. Migration 0004_attendance từ 0003. Nhờ Sơn rà migration và thứ tự khóa. Chưa áp dụng vào DB nhóm.

110 kiểm thử PostgreSQL gồm 4 ca mới và downgrade. Vitest 3/3, frontend build, lint, format và mypy đạt. Chưa có E2E với Auth thật.

## F04/F05 · CH-903 · 15/12/2026 · Kiểm thử local

Trên nền c267275, thêm 33 ca unit cho UC-10–13 và các nhánh lỗi. Unit riêng đạt 173/173, gồm coverage service.py 163/163 câu lệnh và 58/58 nhánh. Toàn backend đạt 364/364 với PostgreSQL 15.20 và -W error. Đây là kết quả local với fixture. Cần xác minh lại trên RC sau khi ghép Events (#109), Auth (#111) và Notifications (#99, #108).

## CH-903-99 · 15/12/2026

UC-10/11 · Chuẩn hóa N1, N2 và PendingFullFailure theo #99. Caller truyền recipients và NoticeData qua tx hiện tại. Cần ghép provider #108 và Auth #111.

Ghép thử backend với back-end-events 130965d, 422/422 kiểm tra local, gồm 27 ca hợp đồng, 12 ca F07 mô phỏng. Auth và Notifications dùng fixture. N4 còn adapter. Đã sửa body PendingFullFailure theo đặc tả.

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

## CH-128 · 15/12/2026

Thống kê theo chủ sự kiện, chỉ đếm cặp hiện tại. GET /api/events/{event_id}/stats và /api/organizers/me/stats. Hai trang /organizer/stats và /organizer/events/:eventId/stats hoạt động độc lập với điểm danh khi có Auth và service. Chờ ghép vào SCR-08, SCR-10.

1 ca PostgreSQL với nhiều bước gồm kiểm tra 403, dữ liệu rỗng, hủy và đăng ký lại. 3 Vitest đạt, build, lint, format và mypy đạt. Dùng fixture Identity.

## Registrations · 16/12/2026 · Tích hợp Auth sau #141

Nhánh feat/CH-601-registrations-auth nối Bearer và RegistrationsIdentity cho tám API Registrations/F08. Đọc lịch sử, danh sách, điểm danh và thống kê dùng tài khoản hiện tại. Đăng ký và hủy trả 503 trước khi ghi khi chưa có NotificationService. Nối provider vào get_registration_notifications sau #108. Cần phối hợp frontend #142 và kiểm tra lại #109 với dịch vụ thật.

PostgreSQL 15.20, 454/454 test đạt với -W error, 13 test script đạt. Smoke FastAPI dùng token ký trong môi trường test, không thay dependency, đạt. Chưa nghiệm thu đăng nhập từ trình duyệt.
