# AI Usage Log: CampusHub (nhật ký liên tục)

> **Vì sao có file này:** chính sách GenAI của môn bắt buộc mọi PA có AI Usage Log với các cột *Member · Tool · Task / purpose · How the output was verified and changed*. Dùng AI mà không khai báo bị xử lý như vi phạm liêm chính học thuật (slide 00; mục AI Usage Log trong PA1–PA5).
> File này ghi **mỗi phiên dùng AI**. Khi nộp PA, nhóm gom các entry của pha đó thành bảng AI Usage Log trong PA (mỗi dòng PA có thể gộp nhiều entry cùng mục đích).

## Quy tắc ghi

1. **Agent** thêm entry mới **ở đầu** mục "Nhật ký", trước khi kết thúc phiên và trước commit cuối. Mỗi phiên một entry; nếu một phiên làm nhiều issue thì mỗi issue một entry.
2. Agent điền các mục *Agent tự kiểm*. Mục **"Thành viên kiểm tra và chỉnh sửa"** do **người** điền khi review. Agent để trống, ghi `<chờ thành viên điền>`.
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

### AI-004 · 2026-12-05 · CH-007b (#8) · PA5
- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Models và migration cho 6 bảng tag, sự kiện, duyệt.
- **Truy vết:** PA3 §5.2.7–5.2.12, §5.3.2; TC chưa gắn
- **Nhánh / PR:** `feat/CH-007b-event-models` / PR của #8
- **File chính thay đổi:** `back-end/app/models/`, `back-end/alembic/versions/0002_event_tables.py`, `back-end/tests/integration/`, `.github/workflows/ci.yml`
- **Agent tự kiểm:** `ruff check`, `ruff format --check`, `mypy app` sạch; `pytest` local 21 passed, 70 skipped (test PostgreSQL chưa chạy cục bộ).
- ⚠ LỆCH PA: không có. Diễn giải do AI chọn: đề xuất tag trùng so theo `lower(btrim(name))`; lý do/giờ hủy chỉ được có khi `Cancelled`.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-005 · 2026-12-05 · CH-007c (#9) · PA5
- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Models và migration cho 5 bảng tham gia, follow, thông báo.
- **Truy vết:** PA3 §5.2.13–5.2.17, §5.3.2; PA2 §5.3 (N1–N9); TC chưa gắn
- **Nhánh / PR:** `feat/CH-007c-participation-models` / PR của #9
- **File chính thay đổi:** `back-end/app/models/participation.py`, `back-end/alembic/versions/0003_participation_tables.py`, `back-end/tests/integration/`
- **Agent tự kiểm:** `ruff check`, `ruff format --check`, `mypy app` sạch; `pytest` local không chạy được test PostgreSQL (bị skip), kết quả lấy từ CI trong PR.
- ⚠ LỆCH PA: không có. Diễn giải do AI chọn: chỉ N9 không có sự kiện; chỉ N8/N9 có người gửi.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>
