# Báo cáo Unit/Integration Testing của Sơn (PA4 ENV-U / ENV-I)

Ngày 20/12/2026. Người lập: Nguyễn Trường Sơn (24127233), có hỗ trợ Claude Code (AI-071). Bàn giao cho Phạm Nhựt Anh (Test lead) và Lead.
Căn cứ: PA4 §2.2 (Unit, Integration I-1…I-6), §2.5 (môi trường, fixture), §2.8 (trách nhiệm của Sơn). **Đây không phải bản nghiệm thu PA4:** số `pytest passed` không bằng số Test Case Pass. Trạng thái bên dưới chỉ ghi bằng chứng tự động thật; "Pass" chính thức cần đối chiếu expected result của PA4 §4.2 và người duyệt.

## 1. Môi trường và metadata (đo thật ngày 20/12/2026)
| Mục | Giá trị |
|---|---|
| Commit | `main` `2644085` (gồm #212); PR #217 (sửa fixture #206) chưa gộp |
| OS / máy | Windows 11 Pro 10.0.26200, hostname `TruongSon` |
| Python / Node | 3.13.11 / v24.12.0 |
| Thư viện | FastAPI 0.168.0, SQLAlchemy 2.1.10, Pydantic 2.14.4, Alembic 1.20.1, pytest 9.2.0, httpx 0.29.0 (bản cài trong `.venv` backend) |
| PostgreSQL | 15.20 (Docker `postgres:15`, cổng 5433, DB `campushub_test` riêng, test xóa mọi bảng khi xong) |
| Migration | một head `0008_login_lockout`; `alembic upgrade head → downgrade base → upgrade head → check` sạch (đã chạy trên DB tạm, đã xóa) |
| Seed | `python -m app.seed` (10 tag, Admin đầu tiên, MSSV mẫu qua `SEED_*`); đã chạy trên DB tạm 20/12: 10 tag, 1 Admin, 1 MSSV |
| Reset | test tự tạo/xóa bảng trong `campushub_test`; không có script reset riêng cho demo |
| CORS | `CORS_ALLOW_ORIGINS=http://localhost:5173` (mặc định, không wildcard) |
| Secret | không ghi trong repo; `JWT_SECRET` tạm ≥ 32 ký tự đặt qua biến môi trường |
| Lệnh | `pytest -W error --cov=app --cov-branch --junitxml=…` trong `back-end/` |
| Kết quả | 996 test: **994 passed, 2 skipped, 0 failed**, 239 s |

Giới hạn môi trường: một máy Windows, Docker local; không có Neon/Render/Vercel (Lead chốt nghiệm thu local ở #67). Không có PostgreSQL TLS, không đo timing trên host, không k6.

## 2. Unit testing và coverage thực tế (PA4 ENV-U)
Không đặt ngưỡng phần trăm (PA4 cấm "inventing a required percentage"). Coverage mã (94%) đo dòng và nhánh được thực thi; **không** phải độ phủ Test Case PA4 và không chứng minh expected result đúng. Thực đo `--cov=app --cov-branch` trên `main` `2644085`: **94%** (4349 câu lệnh, 208 chưa phủ; 760 nhánh, 90 nhánh chưa phủ). Unit: 22 file trong `back-end/tests/unit/`. Mô-đun thấp nhất: `app/events/repository.py` 73%, `app/events/feedback_qa.py` 71% (mở rộng F12, ngoài trách nhiệm Sơn), `app/events/service.py` 84%. Phần Sơn phụ trách: `app/core/` 100% (riêng `tokens.py` 98%), `app/auth/` 96–100% (`repository.py` 96%, `service.py` 98%).
Chưa làm: đối chiếu từng guard "both outcomes" của `requestParticipation`/`cancelParticipation`/`processDue` (PA4 exit unit); báo cáo decision coverage riêng.

## 3. Integration I-1…I-6 và cơ chế M3/M4/M6/M9
Bảng ánh xạ **theo tên test** (hàm chứa mã `TC_nn`/`TC-nn` trong tên hoặc docstring), kết quả lấy từ `junit` của lần chạy trên. Không phải xác nhận ngữ nghĩa đầy đủ.
Phân loại: **Partial** = có test tự động gắn mã, tất cả pass, chưa đối chiếu expected result từng bước; **Not Run** = Sơn không thấy bằng chứng thực hiện trong repo (không có test gắn mã trong tên/docstring). Không có nghĩa TC chưa được ai chạy: có thể do người khác chạy thủ công/Playwright/k6 mà chưa lưu vào repo; **Blocked** = cần môi trường chưa có; **Fail** = có test fail (không có).

| Nhóm | Test Case PA4 | Test file | Kết quả thực | Trạng thái | Ghi chú / giới hạn |
|---|---|---|---|---|---|
| I-1 | TC-24 Verify participation outcomes using | `test_registration`×4, `test_registration_decisions`×2 | 8 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-1 | TC-27 Verify duplicate request returns current FR-27; UC-10 | `test_registration`×4, `test_registration_http_concurrency`×1, `test_registration_decisions`×1 | 55 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-1 | TC-31 Verify re-request after user cancellation/ FR-31; UC-10 | `test_registration`×3 | 4 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-1 | TC-66 Verify stale cancellation cannot cancel a FR-27, FR-31; | `test_registration`×1 | 1 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-2 | TC-29 Verify Registered cancel before C | `test_registration`×2, `test_registration_decisions`×1 | 6 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-2 | TC-62 Verify accepted Pending rejected full | `test_registration`×2 | 3 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-2 | TC-42 Verify business/history/notices are | — | 0 pass / 0 skip / 0 fail | Not Run | không thấy test gắn mã trong repo; chưa có bằng chứng thực hiện (không suy ra là chưa chạy) |
| I-2 | TC-95  | `test_admin_reviews`×1, `test_registration`×2 | 4 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-3 | TC-36 Verify current-MSSV own history and | `test_registration`×2 | 2 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-3 | TC-37 Verify history and roster queries enforce FR-37; UC-11, | `test_registration`×2 | 2 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-3 | TC-107  | `test_registration`×2 | 2 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-4 | TC-25 Verify due Pending release uses | `test_registration`×2 | 3 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-4 | TC-26 Verify startup and scheduled protected FR-26; UC-10, UC | `test_registration`×2, `test_release_recovery`×1 | 7 pass / 0 skip / 0 fail | Partial | tự động pass (local/ADR-005 mô phỏng); webhook host thật Blocked |
| I-4 | TC-115 Verify missing or wrong scheduler secret | `test_registration`×2 | 3 pass / 0 skip / 0 fail | Partial | tự động pass (local/ADR-005 mô phỏng); webhook host thật Blocked |
| I-5 | TC-60 Verify 5�10 last-seat requests yield | `test_registration`×1, `test_registration_http_concurrency`×1 | 50 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-5 | TC-65 Verify Pending withdrawal after C is | `test_registration`×1, `test_registration_http_concurrency`×1 | 10 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-5 | TC-89 Verify concurrency/integrity under the NFR-02; PA2 �5.2 | `test_event_registration`×1, `test_registration`×1, `test_registration_http_concurrency`×1, `test_release_capacity`×1 | 20 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-6 | TC-33 Verify roster has one current row per | `test_registration`×1 | 1 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-6 | TC-34 Verify roster name/MSSV and current- | `test_registration`×1 | 1 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-6 | TC-35 Verify roster separates Registered/ | `test_registration`×1 | 1 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-6 | TC-36 Verify current-MSSV own history and | `test_registration`×2 | 2 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-6 | TC-37 Verify history and roster queries enforce FR-37; UC-11, | `test_registration`×2 | 2 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| I-6 | TC-107  | `test_registration`×2 | 2 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M6 (clock) | TC-58 Verify new request at C- succeeds | `test_registration`×2, `test_registration_service`×1 | 5 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M6 (clock) | TC-59 Verify Pending reserves no seat before FR-24, FR-25, FR | `test_registration`×1 | 3 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M6 (clock) | TC-63 Verify accepted Pending is processed FR-25, FR-26, FR-3 | `test_registration`×1 | 3 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M6 (clock) | TC-64 Verify post-release non-MSSV | `test_registration`×2, `test_registration_service`×1 | 4 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M6 (clock) | TC-67 Verify Registered cancel accepts C- | `test_registration`×1 | 3 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M6 (clock) | TC-68 Verify event cancel accepts S-24h-/ | `test_event_registration`×2 | 4 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M6 (clock) | TC-96 Verify notification availability (NFR-09) | `pa4_notification_extended`×2, `pa4_notification_timing`×1 | 0 pass / 0 skip / 0 fail | Partial | file `pa4_*` không chạy mặc định (không khớp `test_*`); chạy tay trên DB rảnh, 52 pass ở 20/12; không phải đo timing P07 chính thức |
| M9A–D (guards) | TC-06 Verify protected direct requests recheck FR-06; UC-03,  | `test_auth_dependencies`×2, `test_registration`×2, `test_registration_auth`×1 | 8 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M9A–D (guards) | TC-43 Verify other accounts cannot read/ | — | 0 pass / 0 skip / 0 fail | Not Run | không thấy test gắn mã trong repo; chưa có bằng chứng thực hiện (không suy ra là chưa chạy) |
| M9A–D (guards) | TC-51 Verify non-Admin cannot review events, FR-51; UC-18, | `test_admin_lists`×2 | 2 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M9A–D (guards) | TC-78 Verify logout/disable/Organizer or MSSV FR-05, FR-06, F | `test_auth_dependencies`×3, `test_identity`×1, `test_logout`×1, `test_identity_service`×2 | 14 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M9A–D (guards) | TC-79 Verify JWT signature, before/at/after | `test_auth_dependencies`×1, `test_login`×1, `test_identity_service`×3 | 6 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M9A–D (guards) | TC-87 Verify former Organizer direct | `test_auth_dependencies`×1, `test_registration_auth`×1 | 2 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M9A–D (guards) | TC-90 Verify authorization under the NFR-03 NFR-03; PA2 �5.2; | — | 0 pass / 0 skip / 0 fail | Not Run | không thấy test gắn mã trong repo; chưa có bằng chứng thực hiện (không suy ra là chưa chạy) |
| M9A–D (guards) | TC-91  | — | 0 pass / 0 skip / 0 fail | Not Run | không thấy test gắn mã trong repo; chưa có bằng chứng thực hiện (không suy ra là chưa chạy) |
| M9A–D (guards) | TC-97 Verify privacy (NFR-10) | — | 0 pass / 0 skip / 0 fail | Not Run | không thấy test gắn mã trong repo; chưa có bằng chứng thực hiện (không suy ra là chưa chạy) |
| M3/M4 khác | TC-19 Verify reasoned owner cancel at S-24h | `test_event_registration`×1 | 3 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M3/M4 khác | TC-70 Verify repeat event cancel adds no N4 FR-19, FR-42; | `test_event_registration`×1 | 3 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M3/M4 khác | TC-106  | `test_event_registration`×2, `test_registration`×3, `test_registration_service`×1 | 14 pass / 0 skip / 0 fail | Partial | tự động pass, chưa đối chiếu expected result từng bước |
| M3/M4 khác | TC-110  | — | 0 pass / 0 skip / 0 fail | Not Run | không thấy test gắn mã trong repo; chưa có bằng chứng thực hiện (không suy ra là chưa chạy) |
| M3/M4 khác | TC-111  | — | 0 pass / 0 skip / 0 fail | Not Run | không thấy test gắn mã trong repo; chưa có bằng chứng thực hiện (không suy ra là chưa chạy) |
| NFR-05..07 | TC-92 Verify credential confidentiality under the NFR-05 prof | — | 0 pass / 0 skip / 0 fail | Partial | local: không lộ hash/password (test_login, test_login_lockout, test_admin_lists, CH-802); chưa kiểm log hosted, secret trong build/Git: quét thủ công |
| NFR-05..07 | TC-93 Verify transport under the NFR-06 profile | — | 0 pass / 0 skip / 0 fail | Blocked | cần HTTPS thật (Lead: nghiệm thu local) |
| NFR-05..07 | TC-94 Verify input safety under the NFR-07 profile | — | 0 pass / 0 skip / 0 fail | Partial | API: SQL-like và `<script>` lưu và trả lại như văn bản (test_input_safety); hiển thị an toàn trên UI chưa kiểm (cần Quân) |

PR/commit nguồn của các test: `test_registration*.py`, `test_release_*.py` (CH-601…603, #113–#117, #173), `test_event_registration.py` (#119, #152), `test_login*.py`, `test_auth_dependencies.py`, `test_identity_*` (#141…), `test_rbac_privacy_matrix.py` (#206), `test_input_safety.py`, `test_cors.py` (#212), `pa4_notification_*.py` (#186, #205). Bằng chứng do Nhựt Anh chạy trên máy (15/15 hủy/N4 ở #109) **chưa nằm trong repo** nên không tính vào bảng.

## 4. Các hạng mục Sơn phải audit (PA4 §2.8)
| Hạng mục | Bằng chứng | Trạng thái |
|---|---|---|
| Ràng buộc PostgreSQL, migration | `test_*_schema.py`, `test_identity_schema.py` (`compare_metadata`), CI `alembic upgrade head && downgrade base` | Có bằng chứng tự động |
| Auth/RBAC, API guards | `test_auth_dependencies.py`, CH-802 ma trận 44 endpoint × 9 chủ thể + Visitor (88 passed, 2 skipped; 3 mutation bị bắt) | Có bằng chứng |
| Khóa dòng, đua tranh (M4) | `test_registration_http_concurrency.py`, `test_release_capacity.py`, `test_login_lockout.py` (8 request đồng thời; bỏ FOR UPDATE thì đỏ) | Có bằng chứng |
| Rollback, tiêm lỗi (M3) | `test_event_registration.py` (N4), `test_registration.py` | Có bằng chứng |
| Đồng hồ điều khiển (M6) | `FixedClock`/`Clock` tiêm được, mọi test cấp giờ qua `Clock` | Có bằng chứng |
| Priority Release / ADR-005 | `test_release_recovery.py`, `test_release_capacity.py`, CH-604 (tick `processed 2`, tick 2 `processed 0`); webhook thật và `workflow_dispatch` | Local đạt; host thật Blocked (cần `API_BASE_URL`, `SCHEDULER_SECRET`) |
| Fixture ACC-01, PART-01… | tạo trong từng test; không có bộ fixture dùng chung đặt tên theo PA4 | Một phần |
| **PA4-DEMO-v1** | không có dữ liệu hoặc script nào tên này trong repo; `app.seed` chỉ tạo tag, Admin, MSSV | **Not Run (chưa tồn tại)**, cần Nhựt Anh/Lead quyết định ai tạo |
| Tái lập môi trường | xem #218: README chạy được DB, migration, seed, backend; frontend không gọi được `/api` (thiếu proxy Vite) | Phát hiện, chờ Lead/Quân |

## 5. TC-92, TC-93, TC-94
- **TC-92 (NFR-05):** `PasswordHasher` bcrypt có salt, `repr` không lộ hash (`test_passwords.py`); đăng nhập, khóa tài khoản và danh sách tài khoản không trả hash hay mật khẩu (`test_login.py`, `test_login_lockout.py`, `test_admin_lists.py`, CH-802 `…no_secrets…`). Quét `dist/`, `git grep` và lịch sử bằng mẫu khóa phổ biến: không có khớp (heuristic, không phải công cụ quét secret chuyên dụng). Chưa kiểm: log trên host, bản build triển khai. **Partial.**
- **TC-93 (NFR-06):** HTTPS/TLS và TLS tới database **chưa kiểm chứng**, không có môi trường (nghiệm thu local theo #67). **Blocked.**
- **TC-94 (NFR-07):** SQL-like và `<script>` đi vào API được lưu và trả như văn bản JSON (9 test `test_input_safety.py`). Hiển thị an toàn trên giao diện React (không `dangerouslySetInnerHTML`) mới rà bằng đọc code ở CH-807, chưa chạy kiểm UI: cần Quân phối hợp. Phát hiện: `fullName` không giới hạn độ dài (#214). **Partial.**

## 6. Phát hiện và đề xuất
1. 65 trong các số TC-01…TC-115 chưa có test gắn mã trong tên hoặc docstring test của repo (gồm số không có trong danh mục như TC-44); phần lớn thuộc UI/Playwright/k6/Acceptance của Nhựt Anh, Quân. Đề xuất đặt mã TC vào tên test mới từ nay để truy vết.
2. File `pa4_notification_*.py` không chạy trong `pytest` mặc định; đúng ý PA4 (P07 cần DB rảnh) nhưng CI không bảo vệ chúng.
3. Bộ 15 ca hủy/đồng thời của Nhựt Anh (#109) nên được đưa vào repo.
4. `PA4-DEMO-v1` chưa tồn tại (xem mục 4).
5. #218: proxy Vite.
Việc chờ người khác: Nhựt Anh duyệt expected result và nâng "Partial" lên "Pass"; Quân kiểm UI TC-94; Lead cấp môi trường cho TC-93, TC-26/115 trên host.
