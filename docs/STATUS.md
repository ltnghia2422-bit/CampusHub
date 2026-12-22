# Trạng thái dự án

## CH-904 · 22/12/2026 · Ngô Trung Nghĩa

Gộp `origin/main` `19d56bb` (sau `#261` `UC-03` `/organizer/request` và `#262` `UC-15` `NoticeForm` trên `SCR-10`, merge `22/12 10:25–10:26`) vào PR `#252`. Cập nhật slide [CampusHub-PA1-PA5-Showcase.pptx](presentation/CampusHub-PA1-PA5-Showcase.pptx) và `pa5-implementation-draft.md` §2.2: **14/14 màn hình**, **23/23 UC đã triển khai** (**21/23** tại mốc hạn `21/12` `55c020f`; cách tính mốc `+15/+16 ngày` chờ Lead xác nhận), **nghiệm thu PA4 vẫn Pending RC**. Xác minh `142/142` Vitest (27 file) trên `19d56bb`.

## CH-903 · 22/12/2026 · Phạm Nhựt Anh · PR #265

Hồi quy Events trên nhánh `fix/CH-903-event-boundaries` từ 19d56bb. TC-10 tìm ký tự theo nghĩa đen. TC-16 P9 và TC-72 trả 409 khi trạng thái xung đột. TC-57 chỉ rõ trường trống và đưa focus về trường lỗi. Đạt 17/17 kiểm tra trọng tâm, 72 lượt kiểm tra SCR-09. Minh chứng trên SCRUM-135/136. Đang chờ review và nghiệm thu. TC-42, TC-105 theo dõi riêng ở #263, #264.

## CH-904 · 21/12/2026 · Ngô Trung Nghĩa

Cập nhật trạng thái UC, tính năng và 14 màn hình sau PR `#253` (`main` code `55c020f`, docs `3f40896`) trong `docs/management/reports/pa5-implementation-draft.md` §2.2 và `docs/presentation/CampusHub-PA1-PA5-Showcase.pptx` (PR `#252`). Gộp `origin/main` `3f40896` vào nhánh PR `#252` và xử lý xung đột `AI-LOG.md`. Hiện đạt **14/14 màn hình PA3** và **21/23 UC đã triển khai đầy đủ** (còn 2 Partial: `UC-03` thiếu nút tự xin quyền Organizer, PR `#261` đang mở; `UC-15` `NoticeForm` nằm tại trang Attendance thay vì `SCR-10`, `#259`); **nghiệm thu PA4 vẫn Pending RC**.

## CH-803 · 21/12/2026 · Phạm Nhựt Anh

UC-10, UC-11, UC-13 · Bổ sung kiểm tra giao diện SCR-06 sau SCR-04/05, phục vụ /registrations trong runner. Playwright 42/42 trên Chrome, Edge, Firefox ở 1366 và 360 px với PostgreSQL riêng. Kiểm tra 42 ảnh, 42 JSON và JUnit. Chưa chạy trên RC.

## CH-903 · 22/12/2026 · J04 · SCR-04

Nhánh `fix/CH-903-banner-fallback` từ 19d56bb. Dùng ảnh mặc định nếu trình duyệt không tải được banner. Đã thử JPEG và lỗi 404 trên Chrome, Edge và Firefox tại 360×800 và 1366×768. Chỉ xử lý hiển thị. Chưa chốt upload ở #264.

## CH-504 · 21/12/2026 · Điều hướng SCR-03, SCR-04, SCR-06

Đối chiếu #243 với main 0ca36ef. Giữ Home tại / và Discovery tại /events. Sửa liên kết về danh sách ở chi tiết, lỗi 404, lịch sử trống và tài khoản chưa có MSSV. Bốn khẳng định hồi quy trong EventDetail và MyRegistrations. Bản ghép đạt 117/117 test frontend, lint, typecheck, build, format và kiểm tra điều hướng Edge.

## CH-903 · 22/12/2026 · #267 · Phản hồi J01–J03

SCR-01 giải thích khi phiên hết hiệu lực và giữ đường dẫn quay lại. SCR-03 dùng status cho danh sách trống. SCR-04 hướng dẫn kiểm tra trạng thái sau lỗi. Frontend đạt 148/148, Playwright đạt 36/36 lượt trên ba trình duyệt ở 360 và 1366 px. Chờ review và nghiệm thu thủ công TC-98/99/100.

## CH-406 · 21/12/2026 · SCR-07

Thêm hộp thư cá nhân, số chưa đọc, liên kết sự kiện và đánh dấu đã đọc. Lint, build, format, typecheck và 106 test đạt. Kiểm tra thao tác ghi bằng mock.

## CH-703 · 21/12/2026 · Phạm Nhựt Anh

SCR-10, UC-12 · Danh sách người đăng ký, tìm theo tên đầy đủ hoặc MSSV chính xác, lọc, phân trang và số liệu tổng. Đã kiểm tra Vitest, Edge và ghép với #244 tại máy.

## CH-305 · 21/12/2026 · Phạm Nhựt Anh

SCR-12, UC-18 · Duyệt hoặc từ chối sau xác nhận và ghi chú bắt buộc. So sánh phiên bản, tải lại khi xung đột. Đã kiểm tra Vitest và Edge trên bản ghép.

## CH-304 · 21/12/2026 · Phạm Nhựt Anh

SCR-11, UC-18 · Hàng đợi, lọc trạng thái, phân biệt đề xuất mới và chỉnh sửa, phân trang, tải lại. Đã kiểm tra Vitest và Edge trên bản ghép.

## CH-504 · SCR-03 · 21/12/2026 · Bản tích hợp thử

Trang /events dùng query hiện có để tìm kiếm theo từ khóa, thẻ đồng thời, khoảng ngày, chỗ trống và sắp xếp. Hỗ trợ xóa điều kiện, phân trang và quay lại qua lịch sử trình duyệt. Frontend đạt 93/93. Edge đã kiểm tra với API demo ở 360/768/1280. Nhánh này tách khỏi nhánh discovery của Quân, cần đối chiếu trước khi gửi PR.
## CH-209 · 21/12/2026 · SCR-08

Dashboard Organizer, lọc trạng thái, quyền chỉ đọc, xác nhận gửi duyệt, hủy hoặc xóa nháp. 107 test frontend đạt, trong đó có kiểm tra thao tác qua mock.

## CH-210 · 21/12/2026 · SCR-09

Tạo và sửa sự kiện theo hai bước, chọn hoặc đề xuất thẻ, kiểm tra hạn đăng ký, xác nhận gửi duyệt tại dashboard và xác nhận thay đổi sự kiện đã công bố. GET /api/organizer/events/{event_id} đọc dữ liệu đầy đủ sau khi kiểm tra quyền Organizer và chủ sở hữu. Giữ nguyên endpoint công khai. 111/111 frontend trên nhánh form. Trên bản demo tích hợp cả SCR-07, 107/107 frontend, lint, typecheck, format, build và Ruff, mypy đạt. Sửa fixture dùng đúng chuỗi token. PostgreSQL vào recovery khi chạy toàn bộ backend, 850 đạt, 2 bỏ qua, 160 lỗi kết nối. Chạy lại 160/160 đạt. Edge và API demo đã tạo, đọc, sửa, gửi duyệt một sự kiện mới ở 360/768/1280. Sự kiện thử dừng ở trạng thái chờ duyệt.

## CH-607 · SCR-06 · 21/12/2026 · Bản tích hợp thử

Dựa trên #235, thêm /registrations cho tài khoản có MSSV. Lấy lịch sử theo trang, kiểm tra lại allowed_actions và chu kỳ trước khi sử dụng phần xác nhận hủy hoặc rút hiện có. Frontend đạt 95/95. Edge xác minh đăng nhập, xem lịch sử và giữ chỗ sau khi mở xác nhận ở 360/768/1280. Chưa gửi PR hoặc nghiệm thu RC.

## CH-234 · Rà soát lần hai · 21/12/2026 · Phạm Nhựt Anh

Trang chủ dùng danh sách sự kiện công khai hoặc sự kiện của nhà tổ chức theo quyền. Thêm liên kết tới thống kê và điểm danh, tối ưu bảng, form, thanh điều hướng và bố cục di động. Trên nhánh feat/CH-234-campus-ui, 90/90 test frontend đạt. Kiểm tra với API thật cho cả ba vai trò thay cho dữ liệu mô phỏng lần đầu. 19 trạng thái trên Edge ở 360/768/1280/1366 và Chrome, Firefox ở 360/1366, tổng cộng 152 lượt hiển thị. Không ghi nhận tràn ngang toàn trang, chữ dưới 16 px hoặc tương phản chữ dưới 4,5:1 trong mẫu đo.

Đối chiếu PA2 trang 79–80 và PA3 §6 trên nhánh này. SCR-01/02/04/05/13 có giao diện chính. SCR-03/08/10 có một phần. SCR-06/07/09/11/12/14 chưa có trang riêng. Tùy chọn email không thay thế hộp thư. Duyệt cấp quyền Organizer khác duyệt sự kiện. Cần xác minh các luồng còn thiếu với nhóm trước khi nghiệm thu.

## CH-234 · 21/12/2026 · Phạm Nhựt Anh

Đã kiểm tra nhánh feat/CH-234-campus-ui trên 11 route hiện có. 87 test frontend đạt, lint, typecheck, format và build đạt. Edge kiểm tra 14 trạng thái ở 360×800, 768×800 và 1280×800. Chữ hiển thị được lấy mẫu từ 16 px, tương phản từ 4,5:1. Bảng rộng cuộn trong vùng riêng. Luồng sinh viên dùng API thật, giao diện quản trị và ban tổ chức dùng phản hồi mô phỏng. Cần review và đối chiếu với dữ liệu thật của hai vai trò này. Không xác nhận SCR-06 hoặc nghiệm thu RC.
## #218 · 21/12/2026 · Phạm Nhựt Anh

Chuyển tiếp /api từ Vite tới 127.0.0.1:8000 trong môi trường dev và bổ sung cách kiểm tra trong readme. npm ci, lint, format, typecheck, 84 test và build đạt. Edge qua Vite trả JSON cho /api/tags. Đăng nhập, đăng ký, F5 và hủy trả đủ 30 ghế. Trang gốc chỉ hiển thị tiêu đề. Chưa kiểm tra production.

## CH-804 · TC-88 · 21/12/2026 · Phạm Nhựt Anh

Thử DB_POOL_SIZE=15 thay cho 5 với cùng trần 15 kết nối mỗi worker. Kết quả trên PostgreSQL 15 riêng đạt 12/12 nhóm P95, cấu hình gốc đạt 10/12. Giữ mặc định 5 cho tới khi xác nhận ngân sách kết nối và đo trên P01. Theo dõi #69.

## #214 · 21/12/2026 · Phạm Nhựt Anh

Giới hạn fullName khi đăng ký ở 120 ký tự theo quyết định của Lead. Không thay đổi tên đã lưu. Trước sửa, 121 và 500 ký tự được chấp nhận. Sau sửa, API trả 422 và không tạo tài khoản. Tên Unicode 120 ký tự trả 201. Đạt 382 test unit và tích hợp đăng ký, Ruff và mypy.

## CH-803 · SCR-05 · 21/12/2026 · Phạm Nhựt Anh

Playwright bấm nút đăng ký, xác nhận hủy/rút trên SCR-04 và kiểm tra trạng thái cùng số ghế trên SCR-05. 42/42 lượt trên Chrome, Edge và Firefox ở hai kích thước, gồm 12 lượt TC-32. Theo PA4 tr. 121, ca Hybrid còn mở. SCR-04 tự đọc lại sau lỗi và chưa có nút kiểm tra lại riêng. Lịch sử dùng API cho tới khi có SCR-06.

## CH-903 · TC-38 (#219) · 20/12/2026 · Phạm Nhựt Anh

Đã kiểm tra P1–P7 trên PostgreSQL 15, so sánh người nhận thực tế với tám hộp thư qua API ở mỗi tình huống. Đạt 7/7 riêng và 130/130 trong nhóm có TC-38. Tính một ca cha trong PA4. Chờ xác nhận trên bản triển khai.

## CH-407 · SCR-05 · 21/12/2026 · Phạm Nhựt Anh

SCR-05 chỉ dùng kết quả vừa ghi khi điều hướng PUSH. Khi tải lại hoặc quay lại, đọc trạng thái hiện tại từ máy chủ. Test hồi quy thất bại trước sửa. Sau sửa 84/84 Vitest, lint, format, typecheck và build đạt. Chromium với API mô phỏng đọc lại một lần khi F5 và hiển thị đúng trạng thái đã hủy. Chưa chạy trên RC.

## Báo cáo Testing và Governance của Sơn · 20/12/2026 · Sơn

PR #213 đã merge (Lead, không có review). Mới: `docs/management/pa4-unit-integration-report-son.md` (PA4 ENV-U/ENV-I, trạng thái Partial/Blocked/Not Run, không gán Pass chính thức) và `docs/management/repo-governance-report-son.md` (PA1 WBS 1.6.2: `main` chưa được bảo vệ, 3/68 PR có approval chính thức). PR #217 đã merge và #216, CR #191 đã đóng. Đang mở: PR #220, #218 (thiếu proxy Vite), #214, #215 (`needs-triage`), CR #180 (Lead đã phê duyệt, chưa đóng), #181 (4 quyết định lockout chưa có trả lời bằng văn bản). 51 entry AI-LOG (kết quả kiểm chứng của Agent: `docs/management/ai-log-son-verification-results.md`, 45 Verified, 6 Partially, 0 Failed; Human Verification xem AI-LOG) xác nhận: `docs/management/ai-log-son-confirmation-list.md`. Chưa kiểm chứng: HTTPS/TLS (không có cloud).

## CH-803 · TC-32 (#222) · 20/12/2026 · Phạm Nhựt Anh

Hai tình huống đăng ký và hủy bị mất phản hồi sau commit đã đạt 8/8 lượt riêng trên Chromium và Firefox với PostgreSQL 15. Dùng fetch trong trang và kiểm tra dữ liệu khi tải lại. Ca cha vẫn Blocked theo PA4 trang 121, chờ thao tác trên giao diện và đánh giá trực tiếp (#110).

## CH-807 (#65) · 20/12/2026 · Sơn

> **Cập nhật cuối ngày 20/12:** PR #212 đã merge vào `main` (`2644085`) và issue #65 đã đóng. Số liệu 985 passed bên dưới là trên nhánh trước khi gộp lockout; trên nội dung `main` `2644085` là 994 passed, 2 skipped. Hai phát hiện đã thành issue `needs-triage`: #214, #215.

Nhánh `feat/CH-807-cors-security-review` (từ `main` `874f25b`): `CORSMiddleware` theo `CORS_ALLOW_ORIGINS`, 14 test CORS, 9 test input safety, bằng chứng OWASP ở `docs/management/ch-807-security-review.md`. PostgreSQL 15: `pytest -W error` 985 passed, 2 skipped; ruff, mypy sạch. **Chưa kiểm chứng:** HTTPS/TLS và TLS cơ sở dữ liệu (không có cloud). Hai phát hiện chờ Lead: `fullName` không giới hạn độ dài, `/docs` luôn bật.
## CH-803 · 20/12/2026 · Phạm Nhựt Anh

[PR #211](https://github.com/ltnghia2422-bit/CampusHub/pull/211) chuẩn hóa Playwright trên PostgreSQL 15. Sáu tình huống × hai kích thước đạt 36/36 trên Chrome, Edge và Firefox ở Windows trước khi ghép #208 và #209. Ghi đăng ký và đọc lịch sử dùng fetch trong trang. Chờ #110 để kiểm tra SCR-05/06 qua UI.

## Phiên 20/12 (tối) · Sơn

> **Cập nhật cuối ngày 20/12:** #206–#212 đều đã merge; không còn PR #206–#209 đang mở. CH-807 không còn bị chặn (#65 đã đóng).

PR mở, chưa merge: [#206](https://github.com/ltnghia2422-bit/CampusHub/pull/206) CH-802 (ma trận RBAC/riêng tư, 962 passed `-W error`), [#207](https://github.com/ltnghia2422-bit/CampusHub/pull/207) CH-604 (bằng chứng; cron vẫn tắt), [#208](https://github.com/ltnghia2422-bit/CampusHub/pull/208) F09-A nút Save trong SCR-04 (chưa có E2E trình duyệt), [#209](https://github.com/ltnghia2422-bit/CampusHub/pull/209) F01-EXT lockout (migration `0008_login_lockout`, 429), [#210](https://github.com/ltnghia2422-bit/CampusHub/pull/210) phụ lục PA5. **Chờ Lead:** xác nhận 4 quyết định chính sách lockout (#181), `API_BASE_URL`/`SCHEDULER_SECRET` cho CH-604.

## Checkpoint CH-802 (#60) · 20/12/2026 · Sơn

> **Đã lỗi thời (cập nhật cuối ngày 20/12):** PR #206 đã merge (`5c54109`) và #60 đã đóng; mọi mục "chưa làm / bước tiếp theo" bên dưới đã xong hoặc có PR riêng (CH-604 #207, CH-807 #212, F09-A #208, F01-EXT #209, PA5 #210/#213).

**Dừng giữa chừng theo yêu cầu người dùng (tắt máy).** Nhánh `test/CH-802-rbac-privacy-matrix` (từ `main` `cbbc8dd`), đã commit cục bộ, **chưa mở PR, chưa chạy lại toàn bộ suite sau lần sửa cuối**.

- **Đã làm:** `back-end/tests/integration/test_rbac_privacy_matrix.py` (chỉ thêm test, không sửa mã sản xuất): 44 endpoint × 9 chủ thể (user, student, organizer, non-owner, admin, former organizer, 3 tài khoản Disabled) + Visitor, kiểm 401/403 chính xác, không đổi dữ liệu khi bị từ chối (digest DB), token hết hạn/giả/thu hồi/sai scheme → 401, quyền đổi giữa chừng, không leo thang đặc quyền, IDOR To-Do/thông báo/lịch sử, roster chỉ chủ sự kiện, sự kiện chưa publish không công khai, endpoint nội bộ cần secret. Kết quả: file 88 passed, 2 skipped (public list bỏ qua token); toàn backend `-W error` 948 passed, 2 skipped (trước khi thêm digest và đổi tên biến); ruff, format, mypy (54 file), `scripts/tests` 24/24 sạch. Mutation: bỏ check owner roster, bỏ check admin broadcast, bỏ lọc user_id của To-Do → đều bị test bắt.
- **Hành vi đã ghi nhận (không phải lỗi):** đăng ký sự kiện cho mọi tài khoản Active (không MSSV → PendingConfirmation); former Organizer còn đọc `GET /api/organizer/events` của sự kiện mình sở hữu; `/api/events` và `/api/tags` công khai bỏ qua Authorization; hủy đăng ký không có bản ghi → 404.
- **Chưa làm / bước tiếp theo:** (1) chạy lại toàn `pytest -W error`; (2) thêm entry AI-LOG (AI-062, chưa ghi); (3) push nhánh, mở PR theo template (Closes #60, NFR-03/10, PA4 M9B/TC-06/07, Lệch PA: không có), comment bàn giao #60; (4) CH-604 nghiệm thu idempotency release trên PostgreSQL; (5) CH-807 sau khi #60 merge (CORS theo #67); (6) PA5 #17 ghi Deviation TC-80 P3d giữ 403; (7) F09-A tích hợp SaveToTodoButton vào SCR-04 + E2E; (8) F01-EXT #181 migration `0007_login_lockout` (down_revision `0006_student_todos`) cần chốt HTTP status/contract.
- **Môi trường:** `TEST_DATABASE_URL` trong scratchpad `env.sh` (cổng 5433); `JWT_SECRET` đặt tạm; dùng `--basetemp=D:/tmp_pt`.
## CH-604 nghiệm thu (#53) · 20/12/2026 · Sơn

> **Cập nhật:** PR #207 đã merge và #53 đã đóng. Cron vẫn tắt; còn chờ `API_BASE_URL`, `SCHEDULER_SECRET` và một lần `workflow_dispatch` thật.

Trên `main` `98bab92`, PostgreSQL 15: `python -m unittest discover -s scripts/tests` 24/24; `pytest -W error` cho `test_release_recovery.py`, `test_release_capacity.py` và `test_priority_release_endpoint_uses_real_notification_provider` 11 passed. Idempotency: lần gọi `POST /api/internal/registrations/release` đầu `{"processed": 2}`, lần hai `{"processed": 0}`, thông báo N1 và PendingFullFailure ghi đúng một lần mỗi người. Secret sai hoặc thiếu → 403, chưa cấu hình → 503 (CH-802). **Còn chờ:** `API_BASE_URL` và `SCHEDULER_SECRET` trên GitHub, một lần `workflow_dispatch` thật; cron vẫn tắt (comment) theo Lead.

## Review #176 (48a656e) và #186 · 20/12/2026 · Sơn

- [#176](https://github.com/ltnghia2422-bit/CampusHub/pull/176) `48a656e`: JUnit có `TC95C.control.*` và `TC95C.rollback.*` kể cả txid (48850 và 48862 trong lần chạy của tôi), không cần `-s`; hai ca đạt với `-W error`. Giới hạn: chỉ có khi chạy `--junitxml`, txid là của kết nối trong hook, TestClient ném lại `InjectedN5Error` nên không đo HTTP 5xx. Không có lỗi *phải sửa*.
- [#186](https://github.com/ltnghia2422-bit/CampusHub/pull/186) `6db31b3` (xếp chồng trên #173): chạy lại 47 đạt, 5 bỏ qua (N4, HTTP 501), 100 lượt người nhận Pass (U lớn nhất 272 ms). Không có lỗi *phải sửa*; đề nghị sửa chữ "55 thao tác mới" (35 thao tác, 80 lượt là phần mới; 20 mẫu còn lại từ #173), ghi N4 là Blocked, giữ kết luận trong phạm vi TestClient không tải. Chưa approve chính thức.

## F09-A To-Do List · #182 · 20/12/2026 · Sơn

> **Đã lỗi thời một phần (cập nhật cuối ngày 20/12):** #183 và #208 đã merge, CR #180 đã được Lead phê duyệt (issue chưa đóng), SCR-04 đã có và nút Save đã gắn vào. Migration F09-A là `0006_student_todos`; F01-EXT đã merge là `0008_login_lockout`. E2E trình duyệt đã chạy (phụ lục D.4 của PA5). Các đoạn "chưa merge", "SCR-04 chưa có", "F01-EXT chưa viết code" bên dưới là trạng thái cũ.

Nhánh `feat/CH-182-student-todos` (chưa merge). Tính năng nâng cao, nằm ngoài MVP và chưa có trong PA3/PA4, nên PR chờ change request [#180](https://github.com/ltnghia2422-bit/CampusHub/issues/180) được duyệt. Backend: bảng `student_todos` (migration `0006_student_todos`), module `app/todos/`, API `/api/students/me/todos` (tạo, lọc theo `academicYear`/`semester`, sửa, hoàn thành, xóa), chỉ Student Active có MSSV, kiểm lại ở mỗi request, cách ly dữ liệu giữa sinh viên, gắn sự kiện Published (FR-57.1). Frontend: `/student/todos` và `SaveToTodoButton`; SCR-04 chưa có trên `main` nên nút chưa được gắn vào màn hình nào.

PostgreSQL 15.20: 741 test backend đạt (713 trên `main` + 28 mới), ruff, format, mypy sạch, Alembic up/check/down/up sạch. Frontend: lint, format, typecheck, build đạt, 29/29 Vitest. Lệch PA: bảng thứ 17 và module `todos`, thêm cột `updated_at` so với tài liệu nhóm.

Cập nhật 20/12 (trình duyệt): chạy backend và Vite thật với DB riêng, đăng ký và đăng nhập qua `/api/auth/*` (token thật, không sửa SCR-01; Vite dùng proxy tạm không commit). Trên Chromium (Playwright): tạo, hoàn thành, lọc theo học kỳ, sửa (đổi năm học/học kỳ, mô tả, hạn), xóa; dữ liệu còn nguyên sau khi tải lại; Bob không thấy, không sửa, không xóa được việc của Alice (404); tài khoản không có MSSV thấy thông báo 403. `SaveToTodoButton` kiểm riêng bằng trang thử tạm: sự kiện Published lưu được và gắn `relatedEventId`, sự kiện Draft bị từ chối với thông báo. Thêm giao diện sửa và ô mô tả/hạn khi tạo vì lần chạy đầu thiếu "chỉnh sửa". Frontend: 30/30 Vitest. **Chưa nghiệm thu đầy đủ:** SCR-04 và SCR-01 chưa có nên chưa tích hợp; hướng dẫn gắn nút ở `front-end/src/todos/readme.md`; chưa kiểm trên nhiều trình duyệt hay thiết bị; chưa có người khác review.

Tích hợp thử với PR của Quân (20/12, **worktree tạm, không phải `main`**): ghép `feat/CH-182-student-todos` với #187 (`de0743f`) và #190 (`239775b`, SCR-01/SCR-02/Log Out); xử lý xung đột ở `App.tsx` bằng cách giữ cả hai tuyến và xung đột AI-LOG bằng cách giữ cả hai phía. Cây ghép: typecheck, lint sạch, 41/41 Vitest. Chromium với phiên đăng nhập thật (đăng ký qua SCR-02, đăng nhập qua SCR-01, backend và DB riêng đã xóa, Vite proxy tạm): tạo, đánh dấu hoàn thành, sửa (tiêu đề, mô tả), tải lại vẫn còn, xóa; Log Out rồi vào `/student/todos` bị chuyển về `/login?returnTo=%2Fstudent%2Ftodos`. **SCR-04 chưa có**: không có nhánh hay PR nào chứa `EventDetailPage.tsx` trên remote (20/12), nên chưa gắn và chưa kiểm `SaveToTodoButton` trong màn hình sự kiện; API sự kiện trên `main` vẫn trả 501. #190 và #187 chưa merge.

Thứ tự migration (cập nhật 20/12 sau khi #193 vào `main`): `main` có một head `0005_email_notifications`; F09-A là `0006_student_todos` (down_revision `0005_email_notifications`), đã đổi số từ `0005`; `alembic heads` trên nhánh cho đúng một head. F01-EXT khi được duyệt sẽ là `0007_login_lockout`. Test `test_migration_heads.py` báo lỗi khi có hơn một head.

F01-EXT Lockout ([#181](https://github.com/ltnghia2422-bit/CampusHub/issues/181)): đã đăng kế hoạch, **chưa viết code**, chờ người duyệt vì chạm xác thực và giao dịch (AGENTS §6).
## PA5 Mục 2: phụ lục của Sơn · #198 · 20/12/2026 · Sơn

Thêm phụ lục D vào `docs/management/pa5-implementation-draft.md` (không viết PA5 hoàn chỉnh): phần việc đã merge, nhiệm vụ bắt buộc còn mở (#60, #65, #53/#157 chờ Lead; #17 và #67 đã đóng), trạng thái chính xác của F09-A (chưa merge, CR #180 chưa duyệt, nút Save chưa gắn vào SCR-04) và F01-EXT (chưa cài đặt), danh sách peer review, và các điểm bản nháp của Trung Nghĩa cần cập nhật. Chỉ tài liệu, không chạy test mới.

## Đồng bộ main và review #173, #176 · 20/12/2026 · Sơn

> **Đã lỗi thời (cập nhật cuối ngày 20/12):** Events API đã nối thật (không còn 501), #173/#176/#184/#186 đã merge, #17 đã có quyết định (giữ 403), CH-802 và CH-604 đã đóng, CH-807 đã xong.

`main` `bd07202`, PostgreSQL 15.20: 713 backend đạt, ruff, format, mypy (47 file) sạch; `scripts/tests` 24/24; frontend lint, format, typecheck, build đạt, 22/22 Vitest, `npm audit` 0 lỗ hổng. CI sau merge của `main` xanh. `docs/` đã có PA4.

- **Review:** [#173](https://github.com/ltnghia2422-bit/CampusHub/pull/173) (HEAD `1c3f5d7`: 750 đạt, P07 20/20 Pass, U lớn nhất 313 ms, mutation bỏ khóa dòng và đảo FIFO đều bị bắt) và [#176](https://github.com/ltnghia2422-bit/CampusHub/pull/176) (HEAD `c7dd2c2`: 715 đạt ở lần chạy thứ hai, mutation đổi rollback thành commit bị bắt). Cả hai không có lỗi *phải sửa*; chỉ có nhận xét *gợi ý*. Chưa approve chính thức: cần người duyệt xác nhận.
- **Lỗi không thuộc hai PR:** test hai Admin đồng thời của CH-302 fail ngẫu nhiên với `-W error` (main 2/12), CI không dùng cờ này. Đã ghi [#177](https://github.com/ltnghia2422-bit/CampusHub/issues/177) (`needs-triage`).
- **Dependency:** NotificationService thật, Registrations và PriorityReleaseTask đã có trên `main`; TC-26/115 đạt qua #173. CH-303 ([#42](https://github.com/ltnghia2422-bit/CampusHub/issues/42)) đã đóng qua #170; dependency của CH-802 thỏa. Events vẫn 501 (`get_event_service`, `get_tag_service`, `get_current_user`), nên CH-802 giai đoạn 2 bị chặn. Giai đoạn 1 chưa bắt đầu: chờ Lead duyệt kế hoạch ([#60](https://github.com/ltnghia2422-bit/CampusHub/issues/60)).
- **CH-604:** `release-tick.yml` có trên `main`, chỉ `workflow_dispatch`, `schedule` còn comment, chưa có lần chạy nào, chưa có `API_BASE_URL` và `SCHEDULER_SECRET`. #156 đã merge khi job `checks` của PR đỏ (thiếu `Closes #`); [#157](https://github.com/ltnghia2422-bit/CampusHub/issues/157) còn mở, chờ Lead quyết cách nghiệm thu ([#53](https://github.com/ltnghia2422-bit/CampusHub/issues/53)). Không bật cron.
- **Còn chờ Lead:** TC-80 P3d 403/409 ([#17](https://github.com/ltnghia2422-bit/CampusHub/issues/17), đã đóng nhưng chưa có quyết định ghi lại), phạm vi cloud và CORS ([#67](https://github.com/ltnghia2422-bit/CampusHub/issues/67)), CH-807 ([#65](https://github.com/ltnghia2422-bit/CampusHub/issues/65)), người phụ trách tính năng nâng cao ([#153](https://github.com/ltnghia2422-bit/CampusHub/issues/153)).
## CH-302 · #177 · 20/12/2026 · Phạm Nhựt Anh

Khởi tạo tuần tự hai TestClient và đọc hàng đợi bằng hai tài khoản Admin trước khi chạy đồng thời hai POST quyết định. Giữ barrier, kết quả 200/409, version 2 và đúng một N5, một N7. Trên PostgreSQL 15.20, 12 tiến trình pytest độc lập chạy `pytest tests/integration/test_admin_reviews.py -k dual_admin -W error` đều đạt. Phạm vi kết luận giới hạn ở test F07.
## F06-EXT Email Notifications (`#192`, chờ CR `#191`) · 20/12/2026 · Ngô Trung Nghĩa

Triển khai cô lập tính năng mở rộng sau MVP **Mục #7 F06-EXT (`FR-44`, `FR-44.1`, `BR-11`, `N11`)** trên nhánh `feat/CH-192-f06-ext-email-notifications` (chờ CR `#191` được duyệt mới merge):
- **Database & Cấu hình:** Migration additive `0005_email_notifications` thêm `users.email_notifications_enabled BOOLEAN NOT NULL DEFAULT TRUE` (khớp `User` ORM, `alembic downgrade` sạch); cấu hình biến môi trường SMTP/Resend tùy chọn trong `.env.example` (mặc định `EMAIL_ENABLED=false`, `NoopEmailSender`).
- **Backend (`app/notifications/email.py` & `CMP-05`):** Gắn FastAPI `BackgroundTasks` (async dependency cấp app trong `app/main.py`) cùng SQLAlchemy `after_commit` / `after_rollback` cho `record_outcome` (`N1–N7`), `send_to_participants` (`N8`) và `broadcast` (`N9`); chỉ gửi bản sao cho bản ghi mới tạo của người dùng `Active` đang bật tùy chọn; bọc `try/except` ghi log an toàn khi SMTP/Resend timeout để không làm rollback `participations`/`notifications`. Thêm `GET`/`PUT /api/notifications/preferences`.
- **Frontend (`front-end/src/notifications/EmailPreferences.tsx`):** Thêm công tắc `"Receive email notifications"` tại `/settings/notifications` dùng `apiFetch`.

- **Giới hạn & ghi chú vận hành (`FR-44.1`):**
  - Mọi request HTTP (gồm `/api/internal/registrations/release`) đều có `BackgroundTasks` nên gửi bất đồng bộ sau commit, **không chặn phản hồi API**. Riêng luồng không đi qua HTTP request (startup catch-up / tick scheduler gọi trực tiếp trong tiến trình không có `BackgroundTasks`) hiện gửi đồng bộ trong hook `after_commit` (giới hạn `SMTP_TIMEOUT_SECONDS` mỗi người nhận, mặc định 5s; không rollback DB nhưng có thể kéo dài tick).
  - `N9` broadcast gửi tuần tự trong một `BackgroundTask` (chưa có hàng đợi ngoài hay retry); `get_email_settings()` dùng `lru_cache` nên đổi biến môi trường cần khởi động lại service; chưa kiểm thử gửi thật qua SMTP/Resend (mới kiểm qua mock/`NoopEmailSender`).
  - Migration `0005_email_notifications` cùng `down_revision=0004_attendance` với PR `#183` (`0005_student_todos`); PR nào merge sau sẽ đổi số và `down_revision`.

Kiểm chứng: CI PostgreSQL 15 (run `50601504297` trên `0da553c`, xanh 7/7) đạt `ruff check`, `ruff format --check` (109 file), `mypy app` (48 file), **`pytest` 726 passed** (gồm 9 unit test + 4 integration test `test_email_notifications_api.py`: mock SMTP `TimeoutError`, opt-out, replay idempotent, rollback và downgrade/upgrade `0005`); frontend `eslint`, `prettier`, `tsc`, **Vitest 6/6 files (25 passed)**, `vite build`; `scripts/tests` đạt **24/24**. Local trước đó chưa nạp `TEST_DATABASE_URL` nên integration test chạy trên CI.

## PA5 Mục 2 Implementation & Review đồng đội (`#194`) · 20/12/2026 · Ngô Trung Nghĩa

- Hoàn thiện mục **"Thành viên kiểm tra và chỉnh sửa"** cho `AI-024` (`#158`), `AI-025` (`#159`), `AI-026` (`#170`) trong `docs/ai-usage/AI-LOG.md`.
- Lưu bản nháp đầy đủ PA5 Mục 2 Implementation (cấu trúc mã nguồn & mapping PA3 `CMP-01..07`, trạng thái `F01–F11` & `UC-01–UC-23`, thống kê PR & ví dụ peer review, kết quả Static Analysis `0 errors / passed`, bảng Deviations và số liệu Coverage PostgreSQL 15) tại `docs/management/pa5-implementation-draft.md` để ghép cùng Nguyễn Trường Sơn và gửi số liệu cho Lead / Tester.
- Hoàn tất rà soát và để lại nhận xét F06/F07 trên `#108`, `#173`, `#176`, `#184`, `#186` và góp ý CR `#180`; mở CR `#191`, issue `#192` và PR `#193` (xanh 7/7 CI) cho mở rộng `#7 F06-EXT`.

## F07 Admin Event Reviews (`#40–#42`, `Closes #26, #108`) · 19/12/2026 · Ngô Trung Nghĩa

Triển khai đầy đủ backend F07 trong `back-end/app/events/{review_schemas,reviews,review_router}.py` và mount `/api/admin/reviews` trong `back-end/app/main.py` (cô lập hoàn toàn với `events/{service,router,repository,tags}.py` của Lead; xếp chồng trên PR `#159`):
- `CH-301` (`#40`, FR-45, FR-46): `GET /api/admin/reviews` (mặc định lọc hàng đợi mở `PendingReview`/`InReview` chưa invalidated theo FIFO khớp partial index `ix_event_reviews_queue`, hỗ trợ `status`, `kind`, `includeDecided`, `includeInvalidated`), `GET /api/admin/reviews/{reviewId}` (so sánh dữ liệu đã duyệt hiện tại + đề xuất kèm tag + lịch sử; `markInReview=true` không khóa độc quyền và không tăng `version`).
- `CH-302` (`#41`, FR-47..49, BR-05, `#108` mục 2): `POST /api/admin/reviews/{reviewId}/decision` khóa đúng thứ tự `events -> event_reviews` (`FOR UPDATE`), kiểm lại `identity.require_admin` **sau khóa**, đọc `clock.now()` sau khóa, chặn revision khi `proposed_capacity < Registered` (`PendingConfirmation` không chặn) hoặc quá cutoff, thay `event_tags` từ `review_tags`, ghi đủ 3 cột `decision_complete` và ghi `N5`/`N6`/`N7` (chỉ lần đăng đầu, đóng `#26`)/`N3` trong cùng `Tx`.
- `CH-303` (`#42`, FR-51, NFR-03): ma trận phân quyền 6 vai trò trên cả 3 endpoint `/api/admin/reviews/*` (mở khóa `#60` `CH-802` cho Sơn).

Local: `ruff check`, `ruff format --check`, `mypy` sạch; `scripts/tests` đạt 13/13; `pytest -v -W error tests/unit/test_review_schemas.py tests/integration/test_admin_reviews.py` đạt **14/14** trên PostgreSQL 17 cục bộ (gồm race 2 Admin đồng thời bằng `Barrier(2)` và thu hồi quyền Admin sau khóa), độ bao phủ F07 đạt **97%** (`review_router` 100%, `review_schemas` 100%, `reviews` 95%).

## CH-903 · 20/12/2026 · Phạm Nhựt Anh

27 unit test độc lập với #173 trên bd07202. Kiểm tra phân trang, thứ tự FIFO, chuyển chu kỳ, quyền truy cập và ánh xạ lỗi HTTP. PostgreSQL 15.20 với -W error đạt 740/740, gồm 262 unit. Riêng unit của app.registrations đạt 510/570 câu lệnh và 107/128 nhánh. Kiểm tra SQL biên dịch chỉ xác minh cấu trúc truy vấn. Cần PostgreSQL để xác minh khóa thực tế.

## F06 APIs (`#23–#25`, `Refs #26`) · 19/12/2026 · Ngô Trung Nghĩa

Triển khai toàn bộ 7 HTTP API cho F06 trong `back-end/app/notifications/{schemas,repository,service,router}.py` (xếp chồng trên PR `#158`):
- `CH-402` (`#23`, UC-14): `GET /api/notifications` (mới nhất trước, phân trang, `unreadCount`), `POST /api/notifications/{notificationId}/read` (404 khi chạm tin người khác, idempotent), `POST /api/notifications/read-all`.
- `CH-403` (`#24`, UC-15): `POST /api/notifications/events/{eventId}/send` (`N8`, khóa `events` trước khi kiểm `require_owner`, chỉ gửi `Registered`, tiêu đề ≤ 120, nội dung ≤ 2000).
- `CH-404` (`#25`, UC-16): `POST /api/notifications/broadcast` (`N9`, chỉ Admin, gửi toàn bộ tài khoản `Active` loại trùng).
- `CH-405` (`#26`, UC-23): `PUT /api/notifications/organizers/{organizerId}/follow`, `GET /api/notifications/following` (chỉ Student có MSSV, idempotent) và `NotificationService.eligible_follower_ids(tx, organizer_id)` cho `N7` ở F07 (PR #3).

Local: `ruff check .`, `ruff format --check .` (100 file), `mypy app` (44 file) sạch; `scripts/tests` đạt 13/13; `pytest -q -W error` đạt 245/245 (`tests/unit/` + `test_notifications_record_outcome.py` + `test_notifications_api.py` trên PostgreSQL 17 cục bộ), coverage `app/notifications` đạt **98%** (`router` 100%, `schemas` 100%, `service` 99%, `repository` 95%).

## CH-401 (`#22`, `Refs #108`) · 19/12/2026 · Ngô Trung Nghĩa

Triển khai `NotificationService.record_outcome` (PA3 CMP-05, ADR-002, hợp đồng `#99`) trong `back-end/app/notifications/{repository,service}.py` và nối provider thật `build_notification_service()` vào `get_registration_notifications()` trong `back-end/app/registrations/router.py`. `POST /api/registrations/events/{eventId}`, `.../cancel`, startup catch-up và `POST /api/internal/registrations/release` đã hết 503 khi dùng provider thật.

Local: `ruff check .`, `ruff format --check .`, `mypy app` (44 file) sạch; `scripts/tests` đạt 13/13; 131/131 test `notifications` + `registrations` + `attendance` + `statistics` + HTTP concurrency đạt với `-W error` trên PostgreSQL 17 cục bộ (`app/notifications` phủ 95%, `service.py` phủ 100% câu lệnh và nhánh; CI sẽ chạy toàn bộ trên PostgreSQL 15).

Giữ nguyên schema `notification_messages` chuẩn PA2/PA3 (`N1`–`N9`, `PendingFullFailure`, `(kind = 'N9') = (event_id IS NULL)`). Còn lại của Trung Nghĩa: F06 APIs (`#23–#26`), F07 Admin Reviews (`#40–#42`), và chờ Lead chốt hướng xử lý `record_tag_notification` trên `#108`.

## F08 · Kiểm tra tích hợp #155 · 19/12/2026 · Phạm Nhựt Anh

Ghép main ba2ea95 và bản sửa công cụ #172. Đã kiểm tra 22/22 Vitest và 5/5 ca Edge cho F08. Đăng ký, roster và lịch sử chạy qua API với Auth và Notifications thật. Chưa nghiệm thu luồng giao diện F04/F05. Đề nghị duyệt #172 trước #155.

## F08 · API client #142 · 18/12/2026 · Phạm Nhựt Anh

Nhánh local `feat/F08-api-client-142` ghép `main` ff998f1 với client 4448fe0 của Quân. Attendance và Statistics dùng apiFetch. PATCH bị từ chối sẽ ẩn danh sách và không tự gửi lại. 22/22 Vitest và 5/5 ca Edge đạt, gồm JWT hết hạn sau một phút. Đã kiểm tra URL chuyển hướng, còn chờ giao diện đăng nhập và tích hợp #108. Chưa phát hành.

## F01 + CH-010 · Bàn giao ngày 18/12/2026 · Sơn

Lead duyệt gộp CH-101…106 và CH-010 lúc 17/12 15:59 ([#14](https://github.com/ltnghia2422-bit/CampusHub/issues/14), [#10](https://github.com/ltnghia2422-bit/CampusHub/issues/10)). Sáu PR chờ review của người khác, chưa merge, theo thứ tự xếp chồng: [#145](https://github.com/ltnghia2422-bit/CampusHub/pull/145) đăng ký → [#146](https://github.com/ltnghia2422-bit/CampusHub/pull/146) đăng nhập và `/me` → [#147](https://github.com/ltnghia2422-bit/CampusHub/pull/147) đăng xuất → [#149](https://github.com/ltnghia2422-bit/CampusHub/pull/149) Admin đổi MSSV/quyền/trạng thái → [#150](https://github.com/ltnghia2422-bit/CampusHub/pull/150) yêu cầu Organizer → PR danh sách Admin (CH-106). [#148](https://github.com/ltnghia2422-bit/CampusHub/pull/148) seed (CH-010) độc lập, tách từ `main`.

Local trên PostgreSQL 15: 636 test đạt trên nhánh CH-106 (main `aa960fa`: 454), ruff, format, mypy sạch. CI xanh trên #145–#150 tại thời điểm kiểm tra.

Chờ Lead: PA4 TC-80 P3d nêu yêu cầu thua nhận 409, mã trả 403 ([#17](https://github.com/ltnghia2422-bit/CampusHub/issues/17)); `TagService.seed_default_tags()` chưa gọi được vì chưa có repository SQL cho tag ([#10](https://github.com/ltnghia2422-bit/CampusHub/issues/10)). Còn lại ngoài F01: CORS và base URL API ([#67](https://github.com/ltnghia2422-bit/CampusHub/issues/67)), CH-604, CH-802, CH-807.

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

## 18/12/2026 · CH-603 · Nối tác vụ giải phóng ưu tiên cho #53

Bản local dựa trên 20cdacd. Khi có provider #108, app khởi tạo PriorityReleaseTask, chạy khôi phục lúc khởi động và dùng lại tác vụ cho endpoint nội bộ. Khi thiếu provider, tác vụ không chạy và endpoint trả 503 với secret hợp lệ. Chờ kiểm thử provider thật và URL triển khai #67 trước khi Sơn bật lịch gọi 5 phút.

## CH-903 · #175 · 20/12/2026 · Phạm Nhựt Anh

TC-95-C (NFR-08) kiểm tra rollback khi duyệt PublishedRevision qua HTTP. PostgreSQL 15.20 đạt 14/14 ca trong test_admin_reviews.py với -W error. Ca đối chứng xác nhận N5/N3. Ca gây lỗi sau INSERT người nhận N5 cho chủ sự kiện đối chiếu 8 bảng qua kết nối mới, kể cả N1 có sẵn. Chạy từ back-end với TEST_DATABASE_URL riêng đuôi _test và pytest tests/integration/test_admin_reviews.py -k TC_95_C -s -W error. JUnit lưu mã giao dịch, review, sự kiện và người nhận trong TC95C.control và TC95C.rollback. TestClient ném lại InjectedN5Error, không đo mã HTTP 5xx.

## #171 · Frontend · 19/12/2026 · Phạm Nhựt Anh

Khôi phục TypeScript ~5.9 (khóa 5.9.3) do typescript-eslint 8.74.0 yêu cầu <6.1.0. Checkout riêng từ ba2ea95 trên Node 24.22.3 đạt npm ci từ cache, lint, format, typecheck, 6/6 Vitest và build. Chưa thay đổi mã nghiệp vụ.

## CH-903 · TC-96 mở rộng · 20/12/2026 · Phạm Nhựt Anh

Bộ đo riêng trên nền #173 đạt 47 ca, 5 ca N4 bị chặn vì HTTP 501. PostgreSQL 15.20, TestClient không tải, tổng hai tệp 55 hành động và 100 lượt nhận, riêng #186 thêm 35 hành động và 80 lượt nhận. Xem TESTING.md để chạy lại. Chưa nghiệm thu P02.

## CH-801 / CH-903 · Hồi quy PA4 và F08 · 20/12/2026 · Phạm Nhựt Anh

Nhánh test/CH-801-pa4-regressions dựa trên bd07202. Chuẩn hóa 4 ca scheduler, 6 ca cạnh tranh giữa duyệt sức chứa và cấp suất, 27 unit test F08. Bộ backend đạt 750/750, trong đó 262 unit và 488 integration trên PostgreSQL 15.20. Bộ đo P07 riêng cho N1/N2 và cách chạy nằm trong [TESTING](TESTING.md). Không cộng các lần chạy lại vào tổng. TC-26 còn chờ lịch thật, TC-95-C và các trigger còn lại của TC-96 chưa đủ bằng chứng.
