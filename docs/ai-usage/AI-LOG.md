# AI Usage Log: CampusHub (nhật ký liên tục)

### AI-CH903-review · Phạm Nhựt Anh · Codex · 15/12/2026

Sửa nội dung N1/N2 và giao diện F08 sau góp ý #130. Đối chiếu PA2 trang 39, #99 và AGENTS §5. Tái hiện 7 lỗi kỳ vọng trước khi sửa, kiểm tra ngày giờ qua nửa đêm, khóa outcome, từ chối kind ngoài phạm vi và retry qua PostgreSQL. Sau sửa đạt 372/372 Pytest với -W error, 6/6 Vitest và 1 kịch bản Playwright với fixture. Test tiêu đề dạng markup ở F08 không chứng minh màn hình hộp thư F06 đã an toàn.

### AI-CH-129 · Phạm Nhựt Anh · Codex · 15/12/2026

Mở rộng sau MVP. Trang /organizer/events/:eventId/attendance, GET /api/events/{event_id}/attendance và PATCH /api/events/{event_id}/participants/{user_id}/attendance. Chỉ chủ sự kiện Published và Registered, có expectedCycle. Bộ lọc và số liệu toàn sự kiện, tỷ lệ null khi chưa có điểm danh. Migration 0004_attendance từ 0003. Nhờ Sơn rà migration và thứ tự khóa. Chưa áp dụng vào DB nhóm.

110 kiểm thử PostgreSQL gồm 4 ca mới và downgrade. Vitest 3/3, frontend build, lint, format và mypy đạt. Chưa có E2E với Auth thật.

> **Vì sao có file này:** chính sách GenAI của môn bắt buộc mọi PA có AI Usage Log với các cột _Member · Tool · Task / purpose · How the output was verified and changed_. Dùng AI mà không khai báo bị xử lý như vi phạm liêm chính học thuật (slide 00; mục AI Usage Log trong PA1–PA5).
> File này ghi **mỗi phiên dùng AI**. Khi nộp PA, nhóm gom các entry của pha đó thành bảng AI Usage Log trong PA (mỗi dòng PA có thể gộp nhiều entry cùng mục đích).

## Quy tắc ghi

1. **Agent** thêm entry mới **ở đầu** mục "Nhật ký", trước khi kết thúc phiên và trước commit cuối. Mỗi phiên một entry; nếu một phiên làm nhiều issue thì mỗi issue một entry.
2. Agent điền các mục _Agent tự kiểm_. Mục **"Thành viên kiểm tra và chỉnh sửa"** do **người** điền khi review. Agent để trống, ghi `<chờ thành viên điền>`.
3. Ghi sự thật: test fail thì ghi fail; phần nào AI đề xuất bị người bỏ hoặc sửa thì ghi rõ.
4. Không dán secret, mật khẩu, dữ liệu cá nhân thật vào log.
5. Mọi điểm lệch PA hoặc slide ghi bằng dòng bắt đầu `⚠ LỆCH PA:` để dễ tìm khi viết PA5 "Deviations from the Design".

## Mẫu entry

```markdown
### AI-<số thứ tự> · <YYYY-MM-DD> · <ISSUE-KEY> · PA<4|5>

- **Thành viên:** <Họ tên> (người điều khiển Agent)
- **Công cụ / model:** <Claude Code (model…) | ChatGPT | Codex | Copilot | Gemini>
- **Mục đích:** <một câu, ví dụ: "Cài đặt UC-10 phần xác nhận ngay cho tài khoản có MSSV">
- **Truy vết:** UC-xx; FR-xx; BR-xx; AC-Fxx-y; CMP-xx; SCR-xx
- **Nhánh / PR:** `<branch>` / <link PR>
- **File chính thay đổi:** `<path>`, `<path>`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `pytest -q` → <n passed, m failed>; `ruff`/`mypy`/`eslint` → <kết quả>
  - AC đã có test: AC-Fxx-y (`test_...`), …
  - Chưa làm / còn hạn chế: <…>
- ⚠ LỆCH PA: <không có | mô tả + lựa chọn người dùng đã chọn>
- **Đề xuất issue mới:** <không có | …>
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền: đã review gì, sửa gì, bỏ gì, chạy lại test nào>
```

## Ví dụ đã điền

```markdown
### AI-007 · 2026-12-05 · SCRUM-51 · PA5

- **Thành viên:** Nguyễn Trường Sơn
- **Công cụ / model:** Claude Code
- **Mục đích:** Cài đặt RegistrationService.requestParticipation cho tài khoản có MSSV (xác nhận ngay, khóa dòng event).
- **Truy vết:** UC-10; FR-24, FR-25, FR-27; BR-06, BR-07; AC-F04-1, AC-F04-2, AC-F04-3; CMP-04; SD-01
- **Nhánh / PR:** `feat/SCRUM-51-register-event` / #23
- **File chính thay đổi:** `src/backend/app/registration/service.py`, `tests/registration/test_request_participation.py`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `pytest -q` → 48 passed; `ruff check .` → sạch; `mypy app` → sạch
  - AC đã có test: AC-F04-1 (`test_ac_f04_1_mssv_confirmed_immediately`), AC-F04-2 (`test_ac_f04_2_last_seat_concurrency`, 8 luồng), AC-F04-3
  - Chưa làm / còn hạn chế: nhánh Pending cho tài khoản không MSSV để lại cho SCRUM-52
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** thêm index (event_id, status) nếu đo NFR-01 chậm
- **Thành viên kiểm tra và chỉnh sửa:** Sơn đọc lại phần khóa; sửa thứ tự lấy `clock.now()` để nằm sau khi khóa (theo PA3 §3.4); chạy lại test đồng thời 3 lần, đều pass.
```

---

## Nhật ký

<!-- Agent: thêm entry mới ngay dưới dòng này -->

### AI-001 · 2026-12-05 · Phase 0 (#1–#4, #71–#79) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Thực thi Phase 0 theo `docs/management/ke-hoach/06-prompt-claude-code-phase0.md`.
- **Truy vết:** PA1 1.6 (quản trị repo); PA3 ADR-001, ADR-004; CH-001…004; P0-01…08
- **Nhánh / PR:** `chore/phase0` / xem PR "Phase 0"
- **File chính thay đổi:** `AGENTS.md`, `docs/process/`, `.github/`, `back-end/`, `front-end/`, `scripts/`
- **Agent tự kiểm:**
  - Lệnh đã chạy: backend `ruff check`, `ruff format --check`, `mypy app` sạch; `pytest` local 1 passed, 1 skipped (không có DB), CI 2 passed. Frontend `lint`, `format:check`, `typecheck`, `build` sạch, `test` 1 passed. `unittest scripts/tests` 8 passed.
  - CI: PR #80 xanh; 6 nhánh thử cố ý hỏng đều đỏ đúng bước, đã xóa. Lần thử test backend đầu đỏ nhầm ở ruff (AI viết `assert False`), đã làm lại.
  - Hook: 4 thao tác thử trong Claude Code đều bị chặn; `SessionStart` chỉ mới chạy trực tiếp.
  - Sự cố: ổ C đầy làm `npm install` thất bại; chuyển cache và file tạm sang ổ D theo yêu cầu người dùng.
  - Tạo 9 issue #71–#79 trên GitHub.
  - Chưa làm / còn hạn chế: `docker compose up`, `/context`, chạy quy trình bằng Codex, mục cần admin, nhập Jira
- ⚠ LỆCH PA: readme của `auth/` (back-end và front-end) cho nhập MSSV khi đăng ký, trái PA2 FR-01/02; đã sửa theo PA2.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-002 · 2026-12-05 · CH-006 (#6) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Cài đặt CMP-07: cấu hình, session, ranh giới giao dịch, Clock, lỗi chuẩn.
- **Truy vết:** PA3 CMP-07, §4.2, ADR-002, ADR-004; PA2 D03, BR-13; TC chưa gắn
- **Nhánh / PR:** `feat/CH-006-core` / PR của #6
- **File chính thay đổi:** `back-end/app/core/`, `back-end/tests/`
- **Agent tự kiểm:** `ruff check`, `ruff format --check`, `mypy app` sạch; `pytest` local 21 passed, 3 skipped (test PostgreSQL chỉ chạy trên CI). Lần chạy đầu ruff và mypy mỗi lệnh báo 1 lỗi, đã sửa.
- ⚠ LỆCH PA: không có. `TransactionalStore` mới có `begin/commit/rollback`.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-003 · 2026-12-05 · CH-007a (#7) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Models và migration cho 5 bảng danh tính.
- **Truy vết:** PA3 §5.2.1–5.2.6, §5.3.2; TC chưa gắn
- **Nhánh / PR:** `feat/CH-007a-identity-models` / PR của #7
- **File chính thay đổi:** `back-end/app/models/`, `back-end/alembic/versions/0001_identity_tables.py`
- **Agent tự kiểm:** `ruff check`, `ruff format --check`, `mypy app` sạch; `pytest` local 21 passed, 31 skipped (**test PostgreSQL chưa chạy cục bộ**, chỉ chạy trên CI). Ruff báo nhầm S106 ở dữ liệu test, đã đánh dấu `noqa`. AI để `.env.example` trỏ test vào database phát triển (test sẽ xóa dữ liệu), tự phát hiện và tách sang `campushub_test`.
- ⚠ LỆCH PA: không có. Diễn giải do AI chọn: email chuẩn hóa = chữ thường, không khoảng trắng đầu/cuối; yêu cầu Pending không được có cột quyết định.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-004 · 2026-12-13 · CH-007b (#8), CH-007c (#9) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Khôi phục CH-007b (6 bảng sự kiện, migration `0002`) và CH-007c (5 bảng tham gia/follow/thông báo, migration `0003`) từ PR #83 và #84 đã đóng chưa merge; chỉ lấy phần DB (models, migration, test tích hợp), bỏ phần CI/docs.
- **Truy vết:** PA3 §5.2.7–5.2.17, §5.3.2, ADR-002; PA2 BR-04…BR-09, BR-11, BR-16, BR-17, FR-52; TC chưa gắn (bản PA4 chưa có trong repo)
- **Nhánh / PR:** `feat/CH-007-db-schema` / PR thay thế #83 và #84 (số PR ghi trong thân PR)
- **File chính thay đổi:** `back-end/alembic/versions/0002_event_tables.py`, `back-end/alembic/versions/0003_participation_tables.py`, `back-end/app/models/{events,participation,constraints}.py`, `back-end/app/models/{identity,__init__}.py`, `back-end/tests/integration/`
- **Nguồn đã đối chiếu:** PA3 §5.2.7–5.2.17 và §5.3.2 (đọc PDF bằng `pdftotext`, xem ảnh trang khi mất ký hiệu ≥); PA2 BR/FR liên quan; `pr-83`, `pr-84`; `table.md` của Lưu trên nhánh `back-end-events`; PR #103 §4 của Nhựt Anh. Không có đặc tả bảng của Ngô Trung Nghĩa để đối chiếu (3 bảng thông báo/follow chỉ đối chiếu với PA3).
- **Quyết định đã chốt (người điều khiển chọn, Agent không tự quyết):**
  - CHECK cutoff 24–168 giờ ở DB cho `events.cutoff_at` và `event_reviews.proposed_cutoff_at`, không có default ở DB.
  - Không seed 10 tag trong migration này: PA2/PA3 chỉ nêu tên 5 trong 10 tag, việc seed thuộc CH-010.
  - FK dùng `NO ACTION`, không `CASCADE`; `reviewer_id`, `decision_note`, `decided_at` NULL cho tới khi có quyết định cuối (`decision_complete`).
  - Giữ `uq_tag_requests_pending` (thêm ngoài §5.3.2), `first_change_only` và `cycle_no >= 1`, `change_no >= 1` (diễn giải bổ sung §5.2.14), `event_reference` (chỉ N9 có `event_id` NULL), không thêm `updated_at`, không thêm CHECK `follower_id <> organizer_id`.
  - Helper CHECK chuyển sang `app/models/constraints.py`, không đổi hành vi.
- **Agent tự kiểm:**
  - Lệnh đã chạy (cổng 5433): `alembic upgrade head`, `downgrade base`, `upgrade head` đều exit 0; `\dt` ra 17 bảng gồm `alembic_version`; sau `downgrade 0002` còn 12 bảng, sau `downgrade base` chỉ còn `alembic_version`. `ruff check` và `ruff format --check` sạch; `mypy app` sạch (35 file); `pytest -ra` → 112 passed, 0 failed, 0 skipped (test PostgreSQL chạy thật trên `campushub_test`).
  - Đã đối chiếu `\d` của `events`, `event_reviews` và 5 bảng CH-007c với PA3 §5.3.2: đủ index và CHECK.
  - CI: bước tách `ci.yml` khỏi PR #83 làm job `backend` đỏ ở lần đẩy đầu (guard `_test` trong `conftest.py` được giữ, nhưng `ci.yml` vẫn trỏ database `campushub`); Agent không lường trước điều này khi lấy chọn lọc. Đã sửa bằng commit `ci: use a _test database name for integration tests (CH-007)` (3 dòng, giống #83); job `backend` xanh sau đó.
  - Chưa làm / còn hạn chế: CI chưa chạy lúc ghi mục này; chưa gắn mã TC PA4; seed tag (CH-010); không có đặc tả của Trung Nghĩa cho 3 bảng thông báo/follow.
- **Sự cố trong phiên (ghi trung thực):**
  - Cổng 5432 đã bị một PostgreSQL cục bộ (không thuộc dự án) chiếm nên `docker compose up` lỗi; người điều khiển đổi `.env` sang cổng 5433. Agent không kết nối cổng 5432.
  - Lần nạp `.env` đầu báo `line 10: Tests: command not found` và `DATABASE_URL` không vào môi trường. Theo người điều khiển, dòng comment bị dính vào `DATABASE_URL`; họ đã sửa. Agent không đọc `.env` (một lệnh in tên biến để chẩn đoán bị hệ thống chặn, Agent không làm cách khác).
  - Log của `alembic` trống nên kết quả migration được kiểm bằng exit code và `\dt` (không có dòng `Running upgrade`).
  - Đợt đầu máy chưa bật Docker Desktop, `docker compose` không kết nối được daemon.
- ⚠ LỆCH PA: không sửa PA; bổ sung và diễn giải cần reviewer xem: (1) `uq_tag_requests_pending` ngoài §5.3.2; (2) `decision_complete` chặt hơn PA3 (cột quyết định phải NULL khi còn mở); (3) `first_change_only`, `cycle_no >= 1`, `change_no >= 1` là diễn giải §5.2.14; (4) CHECK cutoff ở DB trong khi §5.2.18 nói backend áp dụng; (5) `event_reference` buộc mọi kind khác N9 phải có `event_id` (PA3 chỉ nói N9 không có); (6) không seed tag.
- **Đề xuất issue mới:** CH-010 cần chốt 5 tên tag còn lại; xác nhận phiên bản PA3 gốc (PR #103 nhắc bản 139 trang, repo có 123 trang, người điều khiển báo bản docx và PDF khớp §5); #8 và #9 đang CLOSED dù PR #83/#84 chưa merge.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền: Trường Sơn xác nhận (a) đã tự chạy lại alembic up/down/up và test trên máy của mình; (b) đồng ý 6 điểm ở mục LỆCH PA; (c) việc sửa `.env` ở trên là do mình làm.>

### AI-005 · 2026-12-13 · chưa có issue (đề xuất `feat/CH-006-security-core`) · PA5
- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Lõi bảo mật trong `core/`: băm và kiểm tra mật khẩu bằng bcrypt, cấp và xác thực JWT, cấu hình bảo mật. Không làm API, `auth/service`, tra `token_revocations`, `Principal` hay khóa tài khoản sau 5 lần sai.
- **Truy vết:** PA2 FR-03, FR-05, NFR-04, NFR-05, BR-13, BR-18; PA3 CMP-02, ADR-003, §4.3.5 (`login`, `authenticate`), §5.2.6; AGENTS §5. Dành cho CH-101…103 (các issue này đang CLOSED, chưa làm)
- **Nhánh / PR:** `feat/CH-006-security-core` (tách từ `origin/main`, không chứa commit của nhánh DB) / chưa mở PR
- **Số thứ tự:** dùng AI-005 vì AI-004 đã dành cho PR #104 (nhánh DB) chưa merge.
- **File chính thay đổi:** `back-end/app/core/passwords.py`, `back-end/app/core/tokens.py`, `back-end/app/core/config.py`, `back-end/pyproject.toml`, `.env.example`, `back-end/tests/unit/test_passwords.py`, `test_tokens.py`, `test_config.py`
- **Quyết định đã chốt (người điều khiển duyệt kế hoạch):** nhánh trên; `bcrypt>=5.1,<6` và `PyJWT>=2.15,<3` (không passlib; PA3 không chỉ định thư viện); băm `bcrypt(base64(sha256(NFKC(mật khẩu))))`; `SecuritySettings` và `get_security_settings()` tách khỏi `Settings` để Alembic và test DB không cần `JWT_SECRET`; HS256 là hằng trong code, leeway 0, work factor 12, trần JWT 60 phút.
- **Điểm PA không nói, lựa chọn của Agent (đã nêu trong kế hoạch):** HS256; SHA-256 trước bcrypt vì bcrypt 5 ném `ValueError` quá 72 byte mà BR-18 cho 64 *ký tự*; NFKC; "chữ" là `str.isalpha()`, "số" chỉ 0-9; cấm ký tự điều khiển, không cắt khoảng trắng; hết hạn khi `now >= exp`; mọi lỗi giải mã gom một `InvalidTokenError` thông điệp chung; `sub` chỉ nhận số thập phân chuẩn (không `007`, `+7`, chữ số không phải ASCII).
- **Khác kế hoạch (ghi trung thực):**
  - Cấm cả ký tự thay thế đơn lẻ (surrogate, loại `Cs`) bên cạnh ký tự điều khiển: kế hoạch chỉ nêu ký tự điều khiển, nhưng chuỗi đó không mã hóa được UTF-8 và sẽ làm `hash` ném lỗi.
  - `JWT_SECRET` mẫu trong `.env.example` là `change-me`, cố ý ngắn hơn 32 ký tự: sao chép nguyên văn thì ứng dụng từ chối chạy cho tới khi thay, tránh một secret mẫu hợp lệ lọt vào môi trường thật.
  - Lần chạy `ruff` đầu có 4 lỗi ở code/test (2 dòng quá dài, 2 cảnh báo S105 nhầm trên dữ liệu test, đã đánh dấu `noqa`) và một cảnh báo `InsecureKeyLengthWarning` của PyJWT trong test HS384 (đã dùng secret test dài hơn); không có lỗi hành vi.
- **Agent tự kiểm:**
  - Lệnh đã chạy (DB cổng 5433, không chạm cổng 5432): `ruff check .` sạch; `ruff format --check .` sạch; `mypy app` sạch (34 file); `pytest -ra` → 158 passed, 0 failed, 0 skipped. Test không đặt `JWT_SECRET` trong môi trường vẫn pass nên `Settings` và Alembic không bị ảnh hưởng.
  - Đo bcrypt rounds=12 trên máy dev (Intel Core, Windows, Python 3.13.11): băm trung bình 222 ms, kiểm tra trung bình 223 ms (7 lần, bỏ lần khởi động). **Chưa đo trên máy chạy Render.**
  - Chưa làm / còn hạn chế: chưa push, chưa có CI; `auth/` còn phải tra `token_revocations`, đọc lại tài khoản, dựng `Principal`, dùng `dummy_hash` khi email không tồn tại; chưa có issue riêng cho phần việc này.
- ⚠ LỆCH PA: không có. Ghi chú: PA3 gán việc xác thực JWT cho CMP-02 (`auth/`); code đặt phần nguyên thủy không cần DB ở `core/` (theo `Task_Asignment.md` §2.1) và để `auth/` gọi.
- **Đề xuất issue mới:** tạo issue (nhãn `needs-triage`) cho lõi bảo mật này, hoặc gộp vào CH-102; CH-101…103 đang CLOSED dù chưa làm.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền: Trường Sơn xác nhận (a) đã tự chạy lại ruff, mypy, pytest trên máy mình; (b) đồng ý SHA-256 + NFKC và các định nghĩa chữ/số/ký tự cấm ở trên; (c) đo lại thời gian băm bcrypt trên môi trường Render.>

### AI-007a · #109 · Phạm Nhựt Anh · Codex

- Chia sẻ Tx khi Events hủy sự kiện. TC-106 và rollback N4 qua adapter PostgreSQL. Chờ Events nối repository thật và kiểm TC-71/89. Chờ thành viên rà soát.

### AI-007b · CH-602 · Phạm Nhựt Anh · Codex

- UC-11, FR-29–31. Hủy theo cycle và rút Pending qua service và router. 9 ca nghiệp vụ và 1 ca HTTP đạt local. Auth và N2 dùng adapter test, chờ tích hợp và review.

### AI-007 · 2026-12-13 · CH-601 · PA5
- **Thành viên:** Phạm Nhựt Anh
- **Công cụ / model:** Codex
- **Mục đích:** Triển khai request_participation trên PostgreSQL 15, kiểm replay, rollback, tranh ghế và release sau commit theo #101.
- **Truy vết:** UC-10, FR-24/25/27/28, NFR-02/08, SD-01, TC-24-A/B, TC-27, TC-31, TC-58, TC-60, TC-64 và TC-95-A.
- **Nhánh / PR:** feat/CH-601-registration, chưa mở PR. AI-006 thuộc PR #103.
- **File chính thay đổi:** back-end/app/registrations/{service,schemas,repository}.py và test unit, integration tương ứng.
- **Agent tự kiểm:** Ruff, format, mypy app đạt. 280 test backend đạt, coverage app.registrations 97%. TC-60 chạy 20 lượt mỗi mức 5/10 session. 8 test scripts đạt.
- **Giới hạn:** Dùng Protocol cho Identity, Notifications và Release. Adapter test ghi N1 trong cùng Tx. Chờ #99, Auth, release thật và API contract. Chưa có HTTP endpoint hay nghiệm thu toàn hệ thống.
- **Thành viên kiểm tra và chỉnh sửa:** Chờ review.

### CH-801 · 15/12/2026 · #124 · Phạm Nhựt Anh · Codex

- TC-27/60/65 và một phần TC-89. Chuyển năm kịch bản HTTP từ bộ QA local sang fixture có sẵn trên main. Tách ứng dụng theo người dùng khi tranh ghế, giữ chung DB, không thêm dependency hoặc mã ứng dụng.
- Kiểm chứng bằng pytest và PostgreSQL 15. Đối chiếu PID, thứ tự lấy khóa, trạng thái HTTP, số ghế, lịch sử và thông báo. Identity và Notices dùng fixture kiểm thử.

### AI-008 · 2026-12-13 · #109, CH-602, CH-603 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ / model:** Codex
- **Mục đích:** Bổ sung cancel_for_event dùng chung Tx, hủy đúng cycle, rút Pending, FIFO và hai cách gọi tick.
- **Truy vết:** UC-09/10/11, FR-19/25/26/29–31, ADR-002/005. TC-25/26/29/30/31/59/62–67/89/95-B/106/107/115.
- **Nhánh local:** feat/CH-601-event-cancellation-109 → feat/CH-602-cancellation → feat/CH-603-priority-release. Chưa mở PR.
- **File:** app/registrations, app/main.py, .env.example, tests/integration/test_registration.py.
- **Tự kiểm:** PostgreSQL 15.20, 306 test backend đạt, coverage registrations 96%. Ruff, format, mypy và 8 test scripts đạt. Một cảnh báo Starlette về httpx.
- **Giới hạn:** Events chưa có repository. TC-71 chưa chạy đủ luồng revision. TC-89 mới kiểm các thao tác tranh khóa phía đăng ký. Adapter test cho Auth và Notifications. Route hủy chưa nối dependency thật, startup cần truyền release_task và lịch gọi chờ CH-604. Chưa nghiệm thu deployment.
- **Thành viên kiểm tra và chỉnh sửa:** Chờ review.

### AI-009 · CH-701 · Phạm Nhựt Anh · Codex

- UC-12, FR-33–35/37. Danh sách hiện tại, bộ lọc chính xác và thống kê toàn event. Hai test PostgreSQL/HTTP ROS-01 đạt cho TC-33/34/35/37. Chờ nối Auth, review và xác nhận SCR-10.

### CH-903 · 15/12/2026 · #122 · Phạm Nhựt Anh · Codex

- TC-06/24/25/27/31/62. Tách bốn ca hồi quy Registrations dùng fixture hiện có trên main. Kiểm tra trạng thái DB và khóa thông báo sau khi gọi lặp.
- Lượt đầu đặt lần đăng ký lại đúng cutoff nên bị từ chối. Đã sửa thời gian giả lập về trước cutoff, giữ nguyên quy tắc nghiệp vụ. Kiểm chứng bằng pytest trên PostgreSQL 15, Ruff và mypy.
- Kiểm tra ghép với #119 và #121 trên bản sao cục bộ. Tách vị trí ghi nhật ký và trạng thái để giữ đủ nội dung ba nhánh.

### AI-010 · CH-702 · Phạm Nhựt Anh · Codex

- UC-13, FR-36/37. Truy vấn lịch sử theo tài khoản có MSSV hiện tại, phân trang theo sự kiện, giữ chi tiết đã hủy và thứ tự chuyển trạng thái. TC-36/37 với HIS-01 và 11 sự kiện qua hai trang.
- Backend 310 test đạt trên PostgreSQL 15.20, coverage registrations 96%. Ruff check, format, mypy và 8 test scripts đạt. Chờ Auth thật, SCR-06 và review.

### AI-120 · 14/12/2026 · #120 · Phạm Nhựt Anh · Codex

- CH-903 · Phân biệt mã FR với NFR trong script truy vết PA5. Thêm kiểm thử hồi quy và sinh lại bảng từ backlog.
- Kiểm chứng bằng test thất bại trên mã cũ, 9 test scripts đạt sau sửa, hai lần sinh cho cùng SHA-256. Đối chiếu 18 liên kết bị loại với cột Truy vết của backlog. Còn đủ 53/53 FR Must có issue.

### AI-011 · CH-601 HTTP · Phạm Nhựt Anh · Codex

- FR-24/25/27/28, UC-10. Thêm POST /api/registrations/events/{eventId}, ánh xạ lỗi dùng chung với hủy và kiểm tra OpenAPI. Chấp nhận body trống hoặc {}. Principal do dependency cung cấp.
- Kiểm tra HTTP TC-24/27/28/58/61 trên PostgreSQL 15 với adapter. Toàn backend 312 test đạt, coverage registrations 97%. Ruff, format, mypy và 8 test scripts đạt. Chưa tích hợp Auth, Notifications hoặc bàn giao FE.
- Bàn giao #110 · Đối chiếu bốn route và 14 schema với app.openapi(), bổ sung OpenAPI cùng ví dụ SCR-04/05/06/10 trong docs/design. Chờ Quân và Lead xác nhận CH-011.

### AI-CH-128 · Phạm Nhựt Anh · Codex · 15/12/2026

Thống kê theo chủ sự kiện, chỉ đếm cặp hiện tại. GET /api/events/{event_id}/stats và /api/organizers/me/stats. Hai trang /organizer/stats và /organizer/events/:eventId/stats hoạt động độc lập với điểm danh khi có Auth và service. Chờ ghép vào SCR-08, SCR-10.

1 ca PostgreSQL với nhiều bước gồm kiểm tra 403, dữ liệu rỗng, hủy và đăng ký lại. 3 Vitest đạt, build, lint, format và mypy đạt. Dùng fixture Identity.

### AI-CH903-unit · 15/12/2026 · CH-903 · PA5 · Phạm Nhựt Anh · Codex

- Bổ sung 33 ca unit F04/F05, đo coverage trước và sau, rà cảnh báo. Dùng httpx2 trong dev vì Starlette 1.10 cảnh báo khi chuyển sang httpx. Gọi /health chưa xử lý hết khởi tạo router, nên chuẩn bị OpenAPI trước khi chạy các worker tranh ghế. Giữ nguyên barrier và kiểm tra DB.
- Kiểm chứng trên c267275 cùng thay đổi local, PostgreSQL 15.20. Pytest -W error đạt 364/364, unit riêng 173/173. Ruff, format, mypy và 9 test scripts đạt. Chưa có review của thành viên cho phần thay đổi này.

### AI-CH-903-99 · Phạm Nhựt Anh · Codex · 15/12/2026

UC-10/11 · Chuẩn hóa N1, N2 và PendingFullFailure theo #99. Caller truyền recipients và NoticeData qua tx hiện tại. Cần ghép provider #108 và Auth #111.

Ghép thử backend với back-end-events 130965d, 422/422 kiểm tra local, gồm 27 ca hợp đồng, 12 ca F07 mô phỏng. Auth và Notifications dùng fixture. N4 còn adapter. Đã sửa body PendingFullFailure theo đặc tả.

### AI-CH-903-135 · Phạm Nhựt Anh · Codex · 15/12/2026

#135 · Phân biệt COMPLETED và NOT_PLANNED khi tính tiến độ và xét phụ thuộc. Chỉ coi milestone đã biết có toàn bộ issue hoàn thành là đủ điều kiện. Cần đối chiếu AC với PR và CI.

Bốn test hồi quy phát hiện lỗi trước sửa. Sau sửa 13/13 test scripts đạt, Ruff đạt. Đối chiếu GitHub cho F01 thấy 0/8 hoàn thành và 8 đóng không làm. Chưa có review độc lập.
