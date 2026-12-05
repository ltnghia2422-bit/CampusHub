# CampusHub — Danh sách issue đề xuất (chưa tạo trên GitHub/Jira)

Ký hiệu chủ việc theo `Task_Asignment.md` (D5): **S** = Trường Sơn, **L** = Lưu Trọng Nghĩa, **A** = Nhựt Anh, **T** = Trung Nghĩa, **Q** = Anh Quân.
Cỡ: **S** ≤4h, **M** 4–10h, **L** 10–20h (gợi ý; nhóm chốt bằng PERT). `Dep` = phải xong trước. ID `CH-xxx` là mã tạm; GitHub và Jira sẽ cấp số thật khi tạo.
Mọi issue đều theo Definition of Done (kế hoạch tổng thể §4.3) và có test đi kèm; cột TC lấy từ PA4 (bản trong `pa4/`), chưa đối chiếu từng TC — do prompt P3 làm khi bắt đầu từng issue.

## E0 — Nền tảng (M0)
| ID | Tiêu đề | Chủ | Cỡ | Dep | Truy vết | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| CH-001 | Skeleton backend FastAPI | S | M | – | PA3 ADR-004, CMP-01 | `app/main.py` mount 5 router rỗng; `/health` trả 200; `pyproject` có ruff, mypy, pytest; cấu trúc module khớp mục 1.3 |
| CH-002 | Skeleton frontend Vite/React/TS/Tailwind | Q | M | – | PA3 C1 | `npm run dev/build/lint/test` chạy; có router, ESLint, Prettier, Vitest |
| CH-003 | docker-compose PostgreSQL 15 + `.env.example` + README chạy | S | S | – | PA1 môi trường | `docker compose up` có DB; README hướng dẫn chạy backend/frontend; không commit secret |
| CH-004 | CI GitHub Actions | S | M | 001,002,003 | PA1, PA4, slide 08 | Mỗi PR chạy: ruff, mypy, pytest (service PostgreSQL), eslint, tsc, vitest, build; fail thì chặn merge |
| CH-005 | Bảo vệ `main`, template issue/PR, AI-LOG, thư mục weekly | L | S | – | PA1 1.6.2, slide 00 | Branch protection bật; template có mục truy vết + AI; `docs/ai-usage/AI-LOG.md`, `docs/management/weekly/` có sẵn |
| CH-006 | Core: config, DB session, giao dịch dùng chung, Clock, lỗi chuẩn | S | M | 001 | PA3 CMP-07, BR-13 | Đọc cấu hình từ biến môi trường; `Clock` tiêm được (giả lập thời gian trong test); múi giờ `Asia/Ho_Chi_Minh`; định dạng lỗi thống nhất (mã, thông điệp) |
| CH-007a | Models nhóm danh tính + migration | S | M | 006 | PA3 §5.2.2–5.2.6 | Bảng `eligible_students, users, organizer_requests, identity_actions, token_revocations` đủ khóa/ràng buộc; Alembic up/down chạy |
| CH-007b | Models nhóm sự kiện + migration | S | M | 007a | PA3 §5.2.7–5.2.12 | `tags, tag_requests, events, event_tags, event_reviews, review_tags`; CHECK (thời gian, sức chứa, cutoff 24–168h) |
| CH-007c | Models nhóm tham gia/thông báo + migration | S | M | 007b | PA3 §5.2.13–5.2.17 | `participations, participation_changes, follows, notification_messages, notifications`; unique cặp hiện tại (User,event); partial index theo PA3 §5.3 |
| CH-010 | Seed: Admin đầu tiên, 10 tag, danh sách MSSV mẫu | S | S | 007c | FR-08, FR-52, D02 | Script idempotent; đúng 10 tag (gồm DRL, Mandatory, Business, Study Abroad, Scholarship) |
| CH-011 | Hợp đồng API (OpenAPI) mọi module | L (+S,A,T duyệt) | M | – | PA3 CMP-01, UC-01…23 (D7) | `docs/design/api-contract.md` hoặc OpenAPI: endpoint, quyền, schema, mã lỗi, phân trang 10/trang; Quân xác nhận dùng được cho 14 màn hình |
| CH-012 | FE app shell: router, route guard theo quyền, API client, trạng thái đăng nhập | Q | M | 002, 011 | PA3 §6.1, FR-06 | Route theo sitemap 1.1; guard chặn trái quyền; client gắn JWT, xử lý 401/403 |
| CH-013 | FE thành phần dùng chung | Q | M | 002 | PA3 §6, NFR-11/12 | Header, NotificationBell, EventCard, StatusBadge (Pending/Registered/Event Full/Draft…), Pagination, EmptyState, ConfirmModal, Skeleton; có nhãn trường, focus rõ, tương phản ≥4.5:1 |

## F01 — Xác thực và phân quyền (M1) · `epic:F01`
| ID | Tiêu đề | Chủ | Cỡ | Dep | Truy vết | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| CH-101 | API đăng ký tài khoản | S | M | 007a | UC-01; FR-01,02,08; BR-01,03,18 | Email chuẩn hóa duy nhất; mật khẩu 8–64 ký tự có chữ và số, lưu hash bcrypt; **từ chối mọi MSSV/quyền gửi lên** (D6); tạo User Active quyền thấp nhất |
| CH-102 | API đăng nhập + JWT | S | M | 101 | UC-02; FR-03,04; NFR-04,05 | JWT ≤60 phút; sai mật khẩu/tài khoản bị khóa trả lỗi rõ, không tạo phiên; không lộ hash/secret trong phản hồi. Khóa 5 lần sai là tùy chọn (`prio:could`) |
| CH-103 | Đăng xuất, thu hồi token, dependency phân quyền | S | M | 102 | UC-20; FR-05,06; NFR-03,04 | Token đã đăng xuất bị từ chối; `get_current_user` đọc lại trạng thái/MSSV/quyền mỗi request; `require_student/organizer/admin` trả 401/403 đúng |
| CH-104 | Admin gán/thu hồi MSSV | S | M | 103 | UC-03; FR-02,07; BR-02 | Chỉ Admin; MSSV phải có trong `eligible_students`, chưa dùng; ghi `identity_actions`; mỗi MSSV ≤1 tài khoản |
| CH-105 | Yêu cầu quyền Organizer, Admin duyệt/cấp/thu hồi | S | M | 103 | UC-03,19; FR-07,08 | Mỗi người ≤1 yêu cầu chờ; duyệt/từ chối có lý do; không gỡ được Admin cuối; thu hồi vẫn giữ sự kiện đã tạo |
| CH-106 | Admin xem/tìm tài khoản | S | S | 104 | UC-19; FR-50,51 | Tìm theo tên/email/MSSV/trạng thái; hiển thị cờ MSSV/Organizer/Admin; chỉ Admin |
| CH-107 | FE: SCR-01 đăng nhập, SCR-02 đăng ký, `/me` xin quyền Organizer | Q | M | 012,101,102 | SCR-01,02; UC-01,02,03 | Hiển thị lỗi xác thực/validate, trạng thái loading; sau đăng nhập điều hướng theo quyền |
| CH-108 | FE: SCR-13 quản lý tài khoản, MSSV, yêu cầu Organizer, duyệt tag | Q | L | 104,105,106,202 | SCR-13; UC-03,19; FR-50 | Các thao tác gán MSSV/duyệt có xác nhận; lỗi API hiển thị rõ |

## F06 lõi — Thông báo (M1–M3) · `epic:F06`
| ID | Tiêu đề | Chủ | Cỡ | Dep | Truy vết | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| CH-401 | `NotificationService`: ghi thông báo trong giao dịch của người gọi | T | M | 007c | UC-17; FR-38,42; NFR-08; BR-11,12 | Không tự commit; `outcome_key` duy nhất nên gọi lặp không nhân đôi; mẫu N1–N11; rollback thì không còn thông báo |
| CH-402 | API hộp thư: danh sách, chưa đọc, đánh dấu đã đọc | T | M | 401,103 | UC-14; FR-41,43 | Mới nhất trước; chỉ thấy của mình; đánh dấu một/tất cả; hiển thị trong ≤5 giây sau commit (NFR-09) |
| CH-403 | Organizer gửi tin tùy chỉnh (N8) | T | M | 401,701 | UC-15; FR-39; BR-20 | Chỉ tới người đang Registered của sự kiện mình; tiêu đề ≤120, nội dung ≤2000, không rỗng; trả số người nhận |
| CH-404 | Admin phát thông báo hệ thống (N9) | T | S | 401 | UC-16; FR-40 | Gửi tới mọi tài khoản Active, loại trùng; trả số người nhận |
| CH-405 | Follow/unfollow Organizer + N7 khi đăng lần đầu | T | M | 401,302 | UC-23; FR-53,54; BR-16 | Chỉ tài khoản có MSSV; ≤1 quan hệ/cặp; N7 chỉ lần đăng đầu, không lặp khi duyệt revision |
| CH-406 | FE: SCR-07 hộp thư + chuông | Q | M | 013,402 | SCR-07; UC-14 | Badge chưa đọc; mở thông báo dẫn tới sự kiện; mark all |
| CH-407 | FE: nút Follow trên SCR-04 | Q | S | 405,505 | UC-23 | Chỉ hiện hành động cho Student; trạng thái cập nhật ngay |
| CH-408 | FE: SCR-14 thông báo hệ thống; ô gửi tin ở SCR-10 | Q | M | 403,404 | SCR-14; UC-15,16 | Hiển thị số người nhận; kiểm tra rỗng/độ dài |

## F03 — Quản lý sự kiện (M1, M3) · `epic:F03`
| ID | Tiêu đề | Chủ | Cỡ | Dep | Truy vết | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| CH-201 | API danh sách tag đã duyệt | L | S | 010 | FR-52; BR-17 | Công khai; chỉ tag đã duyệt |
| CH-202 | Đề xuất tag mới + Admin duyệt/từ chối | L | M | 201,103 | FR-52; BR-17 | Chuẩn hóa tên, kiểm tra trùng/gần trùng; quyết định có ghi chú; tag chưa duyệt không gắn được vào sự kiện |
| CH-203 | Tạo sự kiện Draft | L | M | 103,201 | UC-06; FR-15,16; BR-05–09 | Chủ là Organizer; bắt buộc tiêu đề/mô tả/địa điểm/thời gian/sức chứa >0; bắt đầu ở tương lai, kết thúc sau bắt đầu; hạn đăng ký cách bắt đầu 24–168h (mặc định 72h) |
| CH-204 | Sửa Draft/Rejected; xóa Draft | L | M | 203 | UC-07,21; FR-17,20,23 | Chỉ chủ sự kiện; xóa chỉ khi Draft; người khác bị 403 |
| CH-205 | Gửi duyệt (Draft/Rejected → Pending Approval) | L | M | 204 | UC-08; FR-18 | Chỉ trước cutoff C; tạo lần duyệt mới (attempt); gửi lại sau Rejected là attempt mới |
| CH-206 | "Sự kiện của tôi" + chế độ chỉ đọc khi mất quyền | L | M | 205 | UC-22; FR-21,22,23 | Hiển thị trạng thái, kết quả duyệt, lý do từ chối, số Active/sức chứa; mất quyền Organizer thì chỉ đọc, nhãn "No longer an Organizer" |
| CH-207 | Sửa sự kiện Published → revision chờ duyệt | L | L | 302,601 | UC-07; FR-17; BR-04,09 | Dữ liệu công khai không đổi khi chờ; tối đa 1 revision mở; kiểm tra sức chứa ≥ số Registered |
| CH-208 | Hủy sự kiện Published | L | L | 601,401 | UC-09; FR-19; BR-10 | Chỉ khi t ≤ S−24h và có lý do; cùng giao dịch: Registered và Pending → Cancelled by Organizer, hủy revision mở, gửi N4 đúng một lần mỗi người |
| CH-209 | FE: SCR-08 dashboard Organizer | Q | M | 206 | SCR-08; UC-06–09,21,22 | Trạng thái Draft/Pending/Published/Rejected/Cancelled; hành động đúng theo trạng thái |
| CH-210 | FE: SCR-09 tạo/sửa (banner, tag, đề xuất tag, gửi duyệt) | Q | L | 203,204,205,202 | SCR-09; UC-06–08 | Validate phía client trùng quy tắc server; hiển thị lỗi server; xác nhận khi gửi duyệt |

## F07 — Admin duyệt (M1) · `epic:F07`
| ID | Tiêu đề | Chủ | Cỡ | Dep | Truy vết | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| CH-301 | Hàng đợi duyệt và chi tiết duyệt | T | M | 205 | UC-18; FR-45,46 | Phân biệt gửi lần đầu và revision; hiển thị trường đã duyệt và trường đề xuất; mở xem có thể đặt In Review mà không khóa độc quyền |
| CH-302 | Quyết định duyệt/từ chối | T | L | 301,401 | UC-18; FR-47–49; BR-05 | Ghi chú bắt buộc; kiểm tra version/trạng thái nguyên tử (một quyết định/attempt kể cả đồng thời); duyệt lần đầu → Published + N5 (+N7 cho follower); từ chối → Rejected + N6; duyệt revision kiểm tra lại cutoff/sức chứa rồi áp dụng + N3 |
| CH-303 | Kiểm tra quyền Admin trên mọi API duyệt/quản trị | T | S | 302,106 | FR-51; NFR-03 | Test truy cập trực tiếp bằng Organizer/Student/khách đều 403/401 |
| CH-304 | FE: SCR-11 hàng đợi duyệt | Q | M | 301 | SCR-11 | Lọc theo trạng thái, hiển thị loại (mới/revision) |
| CH-305 | FE: SCR-12 chi tiết duyệt (duyệt, từ chối, lỗi, đã duyệt) | Q | L | 302 | SCR-12 | Từ chối chỉ bật khi có ghi chú; hiển thị đủ các trạng thái PA3 §6.2.6; xử lý xung đột quyết định |

## F02 — Khám phá sự kiện (M2) · `epic:F02`
| ID | Tiêu đề | Chủ | Cỡ | Dep | Truy vết | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| CH-501 | API danh sách sự kiện công khai | L | M | 302 | UC-04; FR-09,13 | Chỉ Published; 10 sự kiện/trang, sắp theo giờ bắt đầu rồi ID; có đủ trường theo FR-09 |
| CH-502 | Tìm kiếm và lọc kết hợp AND | L | M | 501,201 | UC-04; FR-10,11,52 | Từ khóa không phân biệt hoa thường; lọc khoảng ngày, Organizer, còn chỗ, tag; trạng thái rỗng rõ; index hỗ trợ NFR-01 |
| CH-503 | API chi tiết sự kiện + trạng thái tham gia của người xem | L | M | 501,601 | UC-05; FR-12,13,14 | Không lộ Draft/Pending/Rejected/Cancelled cho công chúng; người đã đăng ký vẫn xem được sự kiện Cancelled kèm lý do |
| CH-504 | FE: SCR-03 khám phá | Q | M | 013,501,502 | SCR-03 | Ô tìm kiếm, bộ lọc, xóa lọc, phân trang, trạng thái rỗng |
| CH-505 | FE: SCR-04 chi tiết sự kiện | Q | M | 503 | SCR-04 | Hiển thị đủ thông tin; nút hành động theo trạng thái của người xem |

## F04 — Đăng ký sự kiện (M2–M3) · `epic:F04`
| ID | Tiêu đề | Chủ | Cỡ | Dep | Truy vết | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| CH-601 | API đăng ký tham gia | A | L | 302,401 | UC-10; FR-24,25,27,28; BR-06–08; NFR-02 | Khóa dòng sự kiện, đọc lại số Registered; có MSSV → Registered ngay nếu còn chỗ; không MSSV → Pending (không giữ chỗ); hết chỗ → từ chối, không tạo bản ghi; sau cutoff từ chối; gọi lặp trả trạng thái hiện tại, không nhân đôi chỗ/thông báo; N1 chỉ khi thành Registered |
| CH-602 | API hủy đăng ký / rút yêu cầu Pending | A | M | 601 | UC-11; FR-29–31; BR-08,10 | Hủy Registered trước C trả lại 1 chỗ; rút Pending không ảnh hưởng chỗ; có `cycle_no` nên hủy cũ không phá đăng ký lại; đăng ký lại trước C được |
| CH-603 | `PriorityReleaseTask.tick` + `processDue` + endpoint nội bộ có secret | A | L | 601,602 | FR-26; ADR-005; CMP-06 | Chạy khi khởi động và qua endpoint; xử lý Pending theo thứ tự `requested_at` rồi `id`; còn chỗ thì xác nhận (N1), hết thì Rejected Full; chạy lặp không xác nhận hai lần; sai/thiếu secret bị từ chối |
| CH-604 | Workflow GitHub Actions gọi endpoint mỗi 5 phút | S | S | 603,901 | ADR-005; PA4 B06 | Secret lưu ở GitHub Secrets; cron chạy trên nhánh mặc định; ghi log lần gọi (để đo độ trễ) |
| CH-606 | FE: SCR-05 kết quả + trạng thái nút đăng ký trên SCR-04 | Q | M | 601,602,505 | SCR-05; FR-32; NFR-11 | Phân biệt Pending/Registered/Rejected Full/Cancelled; nói rõ Pending không giữ chỗ; tải lại khi mất phản hồi |
| CH-607 | FE: SCR-06 đăng ký của tôi | Q | M | 702 | SCR-06; UC-13; FR-36 | Lịch sử, huy hiệu trạng thái, hủy/rút có xác nhận |

## F05 — Quản lý người tham gia (M2) · `epic:F05`
| ID | Tiêu đề | Chủ | Cỡ | Dep | Truy vết | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| CH-701 | API danh sách đăng ký cho Organizer | A | M | 601 | UC-12; FR-33–35,37 | Chỉ chủ sự kiện; một dòng mỗi (User,event); tìm theo tên/MSSV, lọc trạng thái; đếm Registered/Pending/hủy/sức chứa riêng; người khác 403 |
| CH-702 | API "đăng ký của tôi" | A | M | 601 | UC-13; FR-36,37 | Chỉ của chính mình; có lịch sử và chi tiết sự kiện bị hủy |
| CH-703 | FE: SCR-10 danh sách người tham gia | Q | M | 701 | SCR-10; UC-12 | Tìm, lọc, số liệu tổng hợp, trạng thái rỗng |

## E8 — Chất lượng (M4) · `epic:E8-chat-luong`
| ID | Tiêu đề | Chủ | Cỡ | Dep | Truy vết | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| CH-801 | Test đồng thời: chỗ cuối, release vs hủy vs đổi sức chứa | A | L | 603,207 | NFR-02; PA4 M4 | 5–10 yêu cầu song song, Registered không vượt sức chứa, không bản ghi trùng; chạy trên PostgreSQL thật |
| CH-802 | Ma trận phân quyền và riêng tư | S | M | 303 | NFR-03,10; PA4 M9B | Visitor/User/Student/Organizer/Admin × endpoint: kết quả đúng 401/403/200; không lộ dữ liệu người khác |
| CH-803 | Playwright E2E ≥2 UC × 2 kịch bản | A | L | M3 xong | PA1 1.5.6; PA4 | Luồng chính + luồng thay thế/ngoại lệ chạy tự động trong CI hoặc nightly |
| CH-804 | Seed dữ liệu demo và test hiệu năng k6 | A | M | 502 | NFR-01; P01–P08 | 100–200 sự kiện, 200–500 đăng ký; P95 ≤1s sau khởi động nóng; ghi số mẫu, lỗi timeout riêng |
| CH-805 | Static analysis sạch + báo cáo | Q (FE), S (BE) | M | – | PA1 1.5.5; slide 08 | Ruff, mypy, ESLint không lỗi mở; ảnh chụp kết quả cho PA5 |
| CH-806 | Accessibility và responsive | Q | M | 504 | NFR-12,13 | Bàn phím, focus, tương phản ≥4.5:1; chạy tốt ở 1366×768 và 360×800; Chrome/Edge/Firefox |
| CH-807 | Rà soát bảo mật theo OWASP Top 10 | S | M | 802 | NFR-05–07; slide 09 | CORS chỉ cho domain frontend; không secret trong repo/bundle; tham số hóa truy vấn; checklist A01, A02, A05, A07 có bằng chứng |
| CH-808 | Đợt refactor theo slide 09 | cả nhóm | M | M3 xong | slide 09 | Xử lý code smell (hàm dài, trùng lặp, tham số dài) mà không đổi hành vi; test vẫn xanh |

## E9 — Triển khai và PA5 (M5) · `epic:E9-trien-khai`
| ID | Tiêu đề | Chủ | Cỡ | Dep | Truy vết | Tiêu chí chấp nhận |
|---|---|---|---|---|---|---|
| CH-901 | Triển khai Neon + Render + Vercel | L | L | M3 | PA3 §3.5; NFR-06 | HTTPS; biến môi trường đặt đúng; migration chạy trên Neon; CORS khớp |
| CH-902 | Seed tài khoản demo (User, Student, Organizer, Admin) | L | S | 901,010 | PA1 1.5.8 | Có tài khoản cho giảng viên chấm, ghi trong README |
| CH-903 | Chạy toàn bộ TC PA4, ghi kết quả và danh sách lỗi | A | L | M4 | PA5 §Testing; PA4 exit | Bảng thực thi theo mức (Unit/Integration/System/Acceptance); mỗi lỗi có TC, mức, PR sửa |
| CH-904 | Báo cáo PA5, video ≤10 phút, tag `v1.0.0`, slide trình bày | L + cả nhóm | L | 903 | PA5 (TBD) | Điền PA5 theo mẫu (trạng thái tính năng, sai khác so với PA3, AI log, retrospective) |

Tổng ≈ 70 issue (đếm cả 007a/b/c).

## Thứ tự gợi ý và phân luồng
1. **Đợt 0 (M0)**: 001–007c, 010, 011, 012, 013 (Quân làm 002, 012, 013 song song với backend).
2. **Đợt 1 (M1)**: 101–106 (Sơn), 401 (Trung Nghĩa), 201–205 (Lưu), 301–302 (Trung Nghĩa), FE 107, 210, 304, 305.
3. **Đợt 2 (M2)**: 501–503, 601, 701, 702 (+FE 504, 505, 606, 607, 703, 108, 209).
4. **Đợt 3 (M3)**: 602, 603, 604, 206, 207, 208, 402–405 (+FE 406–408).
5. **Đợt 4 (M4)** và **Đợt 5 (M5)**: E8 rồi E9. Khởi động 801 sớm khi 601–603 xong.

## Nếu thiếu thời gian: thứ tự cắt giảm (vẫn giữ Must trọn vẹn)
Cắt trước: 102 phần khóa 5 lần sai, 808, 207 (revision; vẫn là Must theo PA2 nên chỉ cắt khi bắt buộc và ghi Partial trong PA5), 403/408 (tin tùy chỉnh). Không được cắt: F01 lõi, F03 tạo/gửi duyệt, F07 duyệt, F02, F04 đăng ký/hủy, 603 (đã là yêu cầu PA2) và E8 các mục 801–804. Mọi cắt giảm phải được ghi trong PA5 mục "Feature Status / Deviations" và qua quy trình thay đổi baseline của PA1.
