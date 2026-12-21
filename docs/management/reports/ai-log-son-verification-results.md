# Kết quả kiểm chứng của Agent cho 50 entry AI-LOG của Sơn

Ngày 20/12/2026. Do Claude Code thực hiện theo yêu cầu của Sơn (đang ôn thi). **Đây không phải xác nhận của con người.** Phần "Thành viên kiểm tra và chỉnh sửa" trong AI-LOG vẫn là `<chờ thành viên điền>`; Sơn chỉ cần quyết định chấp nhận hay không kết quả bên dưới rồi tự viết một câu thật vào AI-LOG.

**Cập nhật 20/12 (sau khi #217 merge, #216 và CR #191 đóng):** AI-REVIEW-193 nâng từ Partially lên Verified vì thông tin "chờ CR #191" đã lỗi thời và các điểm review được CR xác nhận bằng mã. Các entry Partially còn lại không đổi.

## Phương pháp (đã chạy hôm nay, `main` `2644085` + nhánh docs)
- Đọc từng entry gốc; kiểm 100% mã commit nêu trong entry tồn tại trong Git (chỉ một chuỗi số là ID lượt chạy CI, không phải commit).
- Mỗi PR nêu trong entry: trạng thái merged, comment/review của Sơn tồn tại (đếm bằng GitHub API); tác giả issue #135/#136 là Sơn.
- Mã: đối chiếu các khẳng định cụ thể (HS256, SHA-256+NFKC+bcrypt, ghim thư viện, `require_owner(owner_id)`, `AccountView`, lockout 5/15, CORS không wildcard, workflow release không có cron, `SaveToTodoButton`…).
- Test: `pytest -W error --cov-branch --junitxml` 994 passed, 2 skipped, 0 failed; số test từng module khớp mức tăng ghi trong entry (register 42, login 23, logout 10, admin_accounts 43, organizer_requests 31, admin_lists 33, seed 16, todos 28, lockout 9, CORS 14, input_safety 9, RBAC 88).
- Tĩnh/migration/frontend: ruff, format (140 file), mypy (58 file) sạch; Alembic một head `0008`, số bảng tại 0001/0002/0003 = 6/12/17 đúng như AI-004, upgrade/downgrade/upgrade/check sạch trên DB tạm (đã xóa); `scripts/tests` 24/24; frontend lint, format, typecheck sạch, Vitest 74/74, build thành công.

- Giới hạn: với entry dạng review/kế hoạch, Agent xác nhận bình luận hoặc review tồn tại trên GitHub, PR đã merge và mã/test liên quan hiện đạt; Agent **không** dựng lại từng phép đột biến hay từng phân tích tĩnh trong quá khứ, cũng không đánh giá lại chất lượng lập luận của review.

## Cách phân loại
- **Verified**: Agent kiểm lại được các khẳng định của entry bằng mã, test, PR hoặc comment; chỉ còn ghi chú không chặn.
- **Partially Verified**: phần lớn kiểm được nhưng còn một phần cần người (quyết định/hành động của Sơn) hoặc cần môi trường chưa có (nên là Blocked ở phần đó).
- **Failed**: khẳng định bị mã/test/GitHub bác bỏ. **Không có entry nào Failed.**
- **Blocked** xuất hiện như thành phần trong cột "Còn tồn tại": scheduler thật, HTTPS/TLS, đo bcrypt trên Render.
- Số test lịch sử (ví dụ 883, 985) không tái hiện được ở đúng commit cũ; đã thay bằng đối chiếu mức tăng theo module và CI của PR.

## Tổng hợp (51 entry gồm AI-072): Verified 45, Partially Verified 6, Failed 0, Blocked (toàn phần) 0

| Mã | Kết quả | Bằng chứng Agent đã kiểm lại | Còn tồn tại / việc của người khác |
|---|---|---|---|
| AI-001 | Verified | PR #80 merged; CI trên main chạy backend/frontend/checks; `scripts/tests` 24/24, ruff/mypy/Vitest/build sạch hôm nay; readme `auth/` không còn MSSV lúc đăng ký (PA2 FR-01/02) | Sự cố ổ C chỉ có lời kể, không kiểm lại được |
| AI-002 | Verified | PR #81 merged; `core/{config,database,store,clock,errors}.py` có; `core/` coverage 100%; test cấu hình 17, Clock/transaction trong 994 pass | Không |
| AI-003 | Verified | PR #82 merged; 5 bảng danh tính; `alembic` 0001 tạo đúng 6 bảng (kể cả `alembic_version`); `test_identity_schema` 28 pass | Diễn giải email chuẩn hóa là quyết định của AI, đã được merge |
| AI-004 | Partially Verified | Chạy lại: 0001→6 bảng, 0002→12, 0003→17 (đúng lời entry); `uq_tag_requests_pending`, `ck_*_decision_complete`, `first_change_only`, `event_reference` có trong DB; upgrade/downgrade/upgrade/check sạch; schema tests 39+21 pass | Cần Sơn: (b) đồng ý 6 điểm lệch PA; (c) việc sửa `.env` do Sơn làm; PR #104 merge khi `checks` đỏ (entry đã ghi) |
| AI-005 | Partially Verified | HS256 hằng, SHA-256+NFKC+bcrypt, ghim `bcrypt>=5.1,<6` và `PyJWT>=2.15,<3`, `SecuritySettings` tách riêng, `JWT_SECRET=change-me` ngắn có chủ ý, hết hạn `now >= exp` đều khớp mã; `test_passwords` 38, `test_tokens` 54, `test_config` 17 pass; `core/` 100% | Cần Sơn: (a) tự chạy lại; (b) đồng ý quyết định SHA-256/NFKC; (c) đo bcrypt trên Render (Blocked, không có cloud). PR #105 merge với CI đỏ (entry đã ghi) |
| AI-010 | Verified | Comment tại #109 tồn tại (5 comment của Sơn); các điểm khóa/giao dịch nêu trong entry đã thành mã: `cancel_event` khóa sự kiện, đọc lại quyền trong cùng `Tx` (PR #152 merged), 50 test hủy/đồng thời pass | Không |
| AI-011 | Verified | Comment tại #111 (4) và #100 (2) tồn tại; #111 đã đóng và `IdentityService` có trên main | Yêu cầu `ON DELETE CASCADE`/xóa tag ngoài PA: đã hỏi Lead, không còn việc |
| AI-018 | Partially Verified | Không commit; các tệp bằng chứng nằm ngoài repo (không kiểm được). Nội dung đã được thay bằng tài liệu trong repo: log CH-805, `ch-807-security-review.md`, test CH-802, phụ lục D | Nhãn "chuẩn bị evidence" là nháp không còn tồn tại; không cần xử lý thêm |
| AI-019 | Verified | Issue #135 do Sơn tạo, đã đóng; sửa ở PR #138 merged; `scripts/tests` 24/24 | Không |
| AI-020 | Verified | Pre-review #130 (2 comment của Sơn), issue #136 do Sơn tạo và đã đóng, sửa N1/N2 ở PR #137 merged | Không |
| AI-021 | Verified | Kế hoạch seed đã đăng ở #10 và #67; Lead trả lời ở #10 (giữ `DEFAULT_TAGS`, không qua `TagService`); `app.seed` chạy đúng trên DB tạm (10 tag, 1 Admin, 1 MSSV) | Bản nháp ngoài repo không kiểm được |
| AI-022 | Verified | Kế hoạch/hợp đồng F01 đã đăng ở #14 (8 comment của Sơn); các mục "ĐỀ XUẤT" sau đó được Lead duyệt và cài đặt (endpoint, mã lỗi) và được ghi Deviations | Bản nháp ngoài repo không kiểm được |
| AI-023 | Verified | Kế hoạch #111 đã đăng; `require_owner(tx, principal, owner_id)` có trong mã; Lead duyệt | Không |
| AI-024 | Verified | Kiểm tra tiến độ/môi trường; baseline 372 (PostgreSQL 15 cổng 5433) là số lịch sử; hôm nay 994 pass | Số 372 lịch sử không tái hiện được |
| AI-031 | Verified | PR #141 merged; `require_*` trả `AccountView` (không lộ `password_hash`); `test_identity_service` 34, `test_auth_dependencies` 38, `test_identity` 5 pass; `auth/` coverage 96–100% | Lần CI đầu đỏ do mô tả PR, đã sửa (entry ghi) |
| AI-032 | Verified | Entry rà AI-LOG; các mục tương ứng có trong AI-LOG hiện tại | Không |
| AI-034 | Verified | `app.seed` có, thoát mã 2 khi thiếu mật khẩu; `test_seed` 16 pass (470−454=16 khớp); tag lệch PA4 (3 tên) và không gọi `TagService`: Lead xác nhận giữ ở #10 (18/12) | Lệch PA4 TAG-01 vẫn còn: ghi ở Deviations |
| AI-035 | Verified | Kiểm tích hợp #145–#151; các PR đều merged; lệch TC-80 P3d và seed đã đăng ở #17, #10 và Lead đã chốt | Không |
| AI-036 | Verified | `test_admin_lists` 33 pass (636−603=33 khớp); route danh sách có; PR merged | Lệch PA (endpoint/422/sắp xếp) đã được Lead duyệt ở #14 |
| AI-037 | Verified | `test_organizer_requests` 31 pass (603−572=31 khớp); route có | Lệch PA (409 already_organizer…) đã được Lead duyệt |
| AI-038 | Verified | `test_admin_accounts` 43 pass (572−529=43 khớp); TC-80 P3d giữ 403: Lead chốt ở #17, ghi Deviation PA5 | Lệch PA4 TC-80 P3d (403 thay 409) vẫn còn, đã chấp nhận |
| AI-039 | Verified | `test_logout` 10 pass (529−519=10 khớp); TC-05 có test | Không |
| AI-040 | Verified | `test_login` 23 pass (519−496=23 khớp); `/me` có | Lệch PA `/me` và mã lỗi đã được Lead duyệt |
| AI-041 | Verified | `test_register` 42 pass (496−454=42 khớp); CH-101 merged | Không |
| AI-048 | Partially Verified | `scripts/tests` 24/24 hôm nay; `release-tick.yml` không có `schedule`/`cron` hoạt động; mypy scripts sạch | Chạy thật `workflow_dispatch` Blocked (thiếu `API_BASE_URL`, `SCHEDULER_SECRET`) |
| AI-049 | Verified | Review PR #158: 1 comment + 1 review (APPROVED) của Sơn; #158 merged; `test_notifications_record_outcome` pass trong 994 | Số 669 là lịch sử |
| AI-055 | Verified | Comment/review của Sơn ở #173 và #176 tồn tại; hai PR merged; test khóa/FIFO/rollback pass; nay 994 | Test F08 trong #173 ngoài MVP: Lead đã xử lý |
| AI-PA5-APPX-198 | Verified | Issue #198 đóng, PR #199 có approval của Lead; phụ lục D được viết lại ở #213 | Nội dung cũ đã bị thay |
| AI-F09A-182 | Verified | `test_todos` 28 + `test_extension_isolation` 3 pass; migration `0006_student_todos`, bảng thứ 17; PR #183 merged; E2E trình duyệt đã chạy (AI-069) | Lệch PA (bảng thứ 17, FR-63, `updated_at`) đã vào CR #180; CR chưa đóng |
| AI-REVIEW-176-186 | Verified | Review của Sơn ở #176 (2) và #186 (1 review + 2 comment) tồn tại; hai PR merged; `pa4_notification_*.py` 52 pass hôm nay | Không |
| AI-F09A-AUDIT-182 | Verified | `test_todos` 28, `test_extension_isolation` 3 khớp entry; `traceability-extensions.md` có | Tham số `academic_year`/`academicYear` đã chấp nhận cả hai |
| AI-F09A-INTEG-182 | Verified | Review ghép thử SCR-01/SCR-02/SCR-04; #187/#190 và #183 đều merged; Vitest 74 pass | Không |
| AI-REVIEW-187-190 | Verified | Review COMMENTED của Sơn ở #187 và #190 tồn tại; hai PR merged; không sửa nhánh Quân | Không |
| AI-REVIEW-189-186-173 | Verified | Review ở #189 (1), #186, #173 (1+1) tồn tại; PR merged; mutation đã hoàn nguyên (worktree không còn) | Không |
| AI-ENV-DEPS-20-12 | Verified | Nằm trong PR #178 merged; môi trường PostgreSQL 15 cổng 5433 đang dùng được | Không |
| AI-MUTATION-20-12 | Verified | Kết quả mutation đã đăng ở #173/#176/#189; Agent chạy lại mutation CH-802 và lockout (bắt được) trong phiên 20/12 | Không |
| AI-REVIEW-184 | Verified | Review của Sơn ở #184 tồn tại; #184 merged; test hai Admin chạy ổn định trong 994 pass với `-W error` | Không |
| AI-F01EXT-PLAN-181 | Verified | CR #180 (3 comment của Sơn) và kế hoạch #181; Lead phê duyệt CR 09:07 UTC; #181 đã đóng | CR #180 vẫn mở (Lead chưa đóng) |
| AI-REVIEW-193 | Verified | Review của Sơn ở #193 (1 comment, 2 review) tồn tại; #193 merged; **CR #191 đã được Lead phê duyệt và đóng (09:07 UTC, COMPLETED)** với đúng các điểm review nêu: migration additive `0005_email_notifications` (có), `EMAIL_ENABLED` mặc định `false` (có trong `email.py`), cô lập khỏi MVP, ghi Deviations PA5; `test_email_notifications` 9 + `test_email_notifications_api` 4 pass | Gửi email thật qua SMTP/Resend không được kiểm (mặc định tắt, không có secret); thông tin "chờ CR #191" trước đây đã lỗi thời |
| AI-SYNC-20-12-C | Verified | Đồng bộ main/#183, SCR-04 và thứ tự migration (`0006`→`0008`, một head) khớp hôm nay | Ghi nhận #60, #65, #53, #180, #181, #191 chờ Lead: nay #60/#65/#53/#181/#191 đã xong, chỉ #180 còn mở |
| AI-F09A-REBASE-182 | Verified | PR #183 merged sau sửa cơ học; một Alembic head; CI xanh | Không |
| AI-063 | Partially Verified | `scripts/tests` 24/24 và 11 test release/idempotency pass (tick1 `processed 2`, tick2 `0`); #207 merged | Chạy workflow thật Blocked (cần `API_BASE_URL`, `SCHEDULER_SECRET` từ Lead) |
| AI-066 | Verified | Phụ lục D cũ (#210 merged); TC-80 P3d giữ 403 theo Lead ở #17 | Nội dung trạng thái PR đã cũ, được thay bởi D.1/D.2 mới (#213) |
| AI-064 | Verified | `SaveToTodoButton` trong `EventDetailPage.tsx`; Vitest 74/74; E2E Chromium thật (AI-069) xác nhận; #208 merged | Student không MSSV thấy nút nhưng bị 403 (hiện lỗi): hành vi đã ghi |
| AI-065 | Verified | Lockout 5/15 phút trong mã; `test_login_lockout` 9 pass (8 request đồng thời 5×401+3×429); migration `0008` up/down/up/check sạch; E2E SCR-01 đạt; #209 merged | 4 quyết định chính sách chưa có trả lời bằng văn bản của Lead; rủi ro DoS ghi ở PA5 D.6 |
| AI-067 | Partially Verified | CORS không wildcard; `test_cors` 14 + `test_input_safety` 9 pass; CodeQL 0 alert; #212 merged; 994 pass | TC-93/NFR-06 Blocked (không có HTTPS); #214 `fullName`, #215 `/docs` chờ Lead |
| AI-068 | Verified | `test_rbac_privacy_matrix` 88 pass, 2 skip; 3 mutation bị bắt; #206 merged | Hành vi "theo thiết kế" (đăng ký không cần MSSV…) cần Lead/Nhựt Anh đồng ý là đúng PA2 |
| AI-069 | Verified | Chạy lại toàn bộ hôm nay trên `main` (994 pass, 94%; ruff/format/mypy; Vitest 74; lint/typecheck/build; `scripts/tests` 24; Alembic một head) khớp entry (số 971 là của `f94aeb9`, +23 từ #212) | E2E chỉ một trình duyệt; hết khóa 15 phút mô phỏng bằng DB |
| AI-070 | Verified | PR #217 merged; Nhựt Anh tự chạy lại và xác nhận; test độc lập không `JWT_SECRET` đạt | Không |
| AI-071 | Verified | Báo cáo Testing/Governance có số liệu đo lại (PR #220); lỗi `rm -rf` và comment #109 sai đã nêu | PR #220 chờ review; Governance cần Lead (bảo vệ `main`…) |
| AI-072 | Verified | Entry có trong AI-LOG, còn `<chờ thành viên điền>`; các con số trong entry (994 passed, 2 skipped; 43/7/0 của danh sách ban đầu; số bảng 6/12/17) khớp lần chạy và bảng này; DB `campushub_verify` đã xóa (chỉ còn `campushub_test`) | Entry mô tả chính lần kiểm chứng này nên chỉ kiểm được độ nhất quán, không có bên thứ hai; PR #220 chờ review |

## Điều kiện còn thiếu của 6 entry Partially Verified (không nâng lên Verified)
| Entry | Điều kiện còn thiếu | Trạng thái |
|---|---|---|
| AI-004 | Sơn tự chạy lại/đồng ý 6 điểm lệch PA, xác nhận việc sửa `.env`; Lead duyệt các điểm lệch | Chờ Sơn và Lead |
| AI-005 | Sơn đồng ý quyết định mật mã; đo bcrypt trên Render | Chờ Sơn; đo Render **chưa kiểm chứng** (không có cloud) |
| AI-018 | Tệp nháp ngoài repo | Không thể kiểm; đã được thay bằng tài liệu trong repo |
| AI-048, AI-063 | Chạy `workflow_dispatch` thật với `API_BASE_URL` và `SCHEDULER_SECRET` | **Chưa kiểm chứng**; Lead cấp secret/URL; cron giữ tắt |
| AI-067 | HTTPS/TLS (TC-93, NFR-06); Lead triage #214, #215 | **Chưa kiểm chứng** (không có HTTPS); chờ Lead |

## Điểm lệch PA của AI-004 và AI-005: cần Lead quyết định (Agent không tự phê duyệt)
| # | Điểm | Đề xuất xử lý |
|---|---|---|
| 004-1 | `uq_tag_requests_pending` ngoài PA3 §5.3.2 | Giữ (chống trùng yêu cầu tag đang chờ, không đổi hành vi thấy được); ghi Deviations PA5, Lead xác nhận |
| 004-2 | `decision_complete` chặt hơn PA3 (cột quyết định NULL khi còn mở) | Giữ; ghi Deviations; Lead xác nhận |
| 004-3 | `first_change_only`, `cycle_no >= 1`, `change_no >= 1` là diễn giải §5.2.14 | Giữ; Lead xác nhận diễn giải |
| 004-4 | CHECK cutoff 24–168 giờ ở DB, trong khi §5.2.18 giao backend áp dụng | Giữ như phòng thủ nhiều lớp; Lead xác nhận hoặc yêu cầu bỏ CHECK |
| 004-5 | `event_reference` buộc mọi kind khác N9 phải có `event_id` | Giữ; Lead xác nhận (PA3 chỉ nói N9 không có) |
| 004-6 | Không seed tag trong migration | **Đã giải quyết**: CH-010 seed, Lead chốt ở #10 (18/12) |
| 005-1 | Băm `bcrypt(base64(sha256(NFKC(mật khẩu))))` vì bcrypt 5 từ chối trên 72 byte mà BR-18 cho 64 _ký tự_; PA không chỉ định | Giữ; Lead xác nhận quyết định mật mã |
| 005-2 | HS256; `isalpha()`/chữ số 0-9; cấm ký tự điều khiển và surrogate; không cắt khoảng trắng | Giữ; ghi Deviations; Lead xác nhận định nghĩa "chữ/số" của BR-18 |
| 005-3 | `JWT_SECRET=change-me` cố ý ngắn hơn 32 ký tự | Giữ (ứng dụng từ chối chạy cho tới khi đặt secret thật) |
| 005-4 | work factor 12 đo 222 ms trên máy dev | Đo trên Render **chưa kiểm chứng**; ghi giới hạn nếu không có cloud |

## Sơn cần quyết định (không cần kiểm lại từng entry)
0. Sơn đã nói chấp nhận kết quả kỹ thuật (20/12/2026). AGENTS.md §10 giao phần kiểm chứng của người cho người điều khiển Agent, nên Agent **không** tự ghi vào AI-LOG; ghi nhận của Sơn đi qua cách ở mục dưới.
1. Chấp nhận hay không kết quả trên. Nếu chấp nhận, ghi vào từng entry một câu đúng sự thật, ví dụ: "Đã đọc `docs/management/ai-log-son-verification-results.md` (Agent kiểm chứng 20/12/2026); chấp nhận kết quả, chưa tự chạy lại test." Không ghi "đã tự chạy" nếu chưa chạy.
2. Chỉ AI-004 và AI-005 còn việc **chỉ Sơn làm được**: AI-004 (b) đồng ý 6 điểm lệch PA, (c) xác nhận việc sửa `.env` là của Sơn; AI-005 (b) đồng ý SHA-256 + NFKC, (c) đo bcrypt trên Render hoặc ghi "chưa đo, không có cloud".
3. Các entry Partially còn lại (AI-018, AI-048, AI-063, AI-067) chờ Lead hoặc môi trường, không cần Sơn kiểm thêm.
