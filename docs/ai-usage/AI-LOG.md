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

Ví dụ giả lập để minh họa cách ghi, không phải bằng chứng công việc, test hoặc liên kết Jira/PR thật. Không dùng số AI/TC/PR trong ví dụ để suy ra trạng thái dự án.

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

### AI-010 · 2026-12-06 · #97, bổ sung PR #98 · PA5
- **Thành viên:** TruongSn (tài khoản thao tác; người review xác nhận người điều khiển).
- **Công cụ / model:** Codex (GPT-6).
- **Mục đích:** Thêm năm bước “Làm code bám PA” vào START-HERE theo phản hồi, tiếp tục cùng PR #98, không merge.
- **Truy vết:** Hướng dẫn dùng FR/UC/BR của PA2, bảng/SCR/component PA3 và mã TC PA4; không sửa nội dung baseline hoặc code sản phẩm.
- **Nhánh / PR:** `docs/rewrite-onboarding` / [Draft PR #98](https://github.com/ltnghia2422-bit/CampusHub/pull/98).
- **File chính thay đổi:** `docs/START-HERE.md`, `docs/STATUS.md`, `docs/ONBOARDING-AUDIT.md`, file log này.
- **Agent tự kiểm:**
  - Mục mới có đúng năm bước; mỗi dòng checklist cần ít nhất một test và mã TC thật của PA4 trong tên test; cột bảng AC ghi câu PA2 → test → kết quả; thiếu hoặc không rõ PA thì hỏi Team Lead/ghi DEVIATIONS, không suy đoán hay tự đặt TC.
  - Giữ khung 10 dòng, hai bảng và sơ đồ; START-HERE tổng 100 dòng, phần dưới khung 85 dòng, trong giới hạn đã giao.
  - Kiểm 216 liên kết tương đối trên 56 tài liệu không lỗi đường dẫn/chữ hoa thường; kiểm năm bước, khung 10 dòng, hai bảng và giới hạn dòng đều đạt; git diff --check đạt. Không chạy lại test sản phẩm cục bộ vì chỉ sửa Markdown; trạng thái CI đúng commit ghi trên PR, không dùng lần chạy cũ thay kết quả mới.
  - Giữ nguyên thay đổi backlog/prompt sẵn có, không thực thi issue ví dụ và không mở PR mới.
- ⚠ LỆCH PA: không sửa baseline; hướng dẫn bổ sung yêu cầu cách truy vết kiểm thử theo phản hồi. Bản PA4 đã điền vẫn chưa có trong repo, không tự đặt mã TC.
- **Đề xuất issue mới:** Không có; tiếp tục #97/PR #98.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-009 · 2026-12-06 · #97, sửa tiếp PR #98 · PA5
- **Thành viên:** TruongSn (tài khoản thao tác; người review xác nhận người điều khiển).
- **Công cụ / model:** Codex (GPT-6).
- **Mục đích:** Sửa START-HERE theo phản hồi, rút phần chi tiết và thống nhất mô tả kiểu merge trên cùng PR #98, không mở PR mới hoặc merge.
- **Truy vết:** PA1 §6.3; ADR-006; yêu cầu phản hồi của người giao việc. FR/UC/TC sản phẩm không áp dụng.
- **Nhánh / PR:** `docs/rewrite-onboarding` / [Draft PR #98](https://github.com/ltnghia2422-bit/CampusHub/pull/98).
- **File chính thay đổi:** `docs/START-HERE.md`, `docs/adr/ADR-006-repo-workflow.md`, `docs/process/review.md`, `docs/process/issue-workflow.md`, `docs/DEVIATIONS.md`, `docs/STATUS.md`, `docs/ONBOARDING-AUDIT.md`, file log này.
- **Agent tự kiểm:**
  - Đọc trực tiếp #3: open, cỡ S, không ghi phụ thuộc; đổi ví dụ chỉ đọc, không thực thi hoặc chuyển trạng thái issue mẫu.
  - Đối chiếu Git: #80–#82 là commit hai parent; bỏ cách viết squash bắt buộc, giữ kiểu merge chung chờ Team Lead chốt và không giảm yêu cầu CI/peer review.
  - START-HERE có 10 dòng thao tác, tổng 94 dòng, phần dưới khung 79 dòng; giữ hai bảng và sơ đồ, bỏ câu lặp "Hoàn tất khi".
  - Kiểm 214 liên kết tương đối trên 56 tài liệu, không lỗi đường dẫn/chữ hoa thường; các kiểm tra số dòng/khung/bảng và git diff --check đạt. Bộ kiểm ban đầu dừng do chuỗi tiếng Việt qua pipeline, đã sửa cách nhận diện và chạy lại thành công; không thay tài liệu để khớp bộ kiểm.
  - CI trên commit mới được ghi bằng kết quả thật trên PR; số liệu lệnh sản phẩm từ AI-008 là lịch sử, không nhận là đã chạy lại trong phiên này.
  - Giữ nguyên thay đổi sẵn có ở backlog/prompt, chỉ commit tài liệu trong phạm vi phản hồi.
- ⚠ LỆCH PA: không sửa baseline; kiểu merge chung và trạng thái ADR-006 vẫn chưa được nhóm chốt, ghi ở DEVIATIONS.
- **Đề xuất issue mới:** Không có; tiếp tục #97/PR #98.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-008 · 2026-12-06 · #97 · PA5
- **Thành viên:** TruongSn (tài khoản thao tác; người review xác nhận thông tin người điều khiển).
- **Công cụ / model:** Codex (GPT-6); dùng công cụ đọc PDF/DOCX để đối chiếu nguồn.
- **Mục đích:** Khảo sát repository và viết lại onboarding, điều hướng, quy tắc agent, tài liệu quy trình; chuẩn bị Draft PR theo yêu cầu.
- **Truy vết:** PA1 §4.1, §6.3; PA3 CMP/ADR; slide 00, 08, 09. FR/UC/TC sản phẩm không áp dụng; không tự đặt mã TC.
- **Nhánh / PR:** `docs/rewrite-onboarding` / [Draft PR #98](https://github.com/ltnghia2422-bit/CampusHub/pull/98), issue #97; commit đầu 289562e.
- **File chính thay đổi:** `readme.md`, `docs/START-HERE.md`, `docs/SETUP.md`, `docs/README.md`, `AGENTS.md`, `CLAUDE.md`, `docs/process/`, `docs/management/ke-hoach/`, `docs/ONBOARDING-AUDIT.md`, `docs/DEVIATIONS.md`; readme module dẫn về ARCHITECTURE.
- **Agent tự kiểm:**
  - Backend ruff check, ruff format --check (50 file), mypy app (32 source) đạt; pytest 21 passed, 31 skipped vì không dùng DB test. Frontend lint/format/typecheck/test/build đạt, một test passed. Unittest scripts tám test passed; trace 53 FR Must có issue.
  - Tạo venv và pip install trong bản sao tạm thành công; npm ci bản sao tạm thành công (283 packages). Uvicorn/Vite và HTTP health/trang đầu 200. Alembic chỉ sinh SQL offline thành công; Docker engine dừng, chưa migration/test tích hợp local.
  - Kiểm 208 liên kết tương đối trên 56 file tài liệu, không lỗi đường dẫn hoặc chữ hoa/thường; AGENTS 88 dòng, CLAUDE chỉ import. Các lần kiểm sau được ghi trên PR/issue.
  - Đọc GitHub: 79 issue, 17 PR, sáu milestone trước khi tạo #97; xác minh #80–#82 không có review. Connector tạo issue bị 403; gh hoạt động khi được phép mạng, dùng để tạo #97 và nhánh.
  - Sai sót khi thao tác: thử Alembic sai thư mục và pipe ngắt SQL sớm; đã kiểm lại đúng thư mục, toàn lệnh exit 0. Pipeline ghi tài liệu gặp BOM/giới hạn lệnh Windows trước khi ghi; đổi sang patch. Không đổi code/test cho khớp kết quả.
  - Bảo toàn bốn thay đổi sẵn có ở backlog/prompt bằng SHA-256, không stage; START-HERE được người giao việc cho phép viết lại. Không sửa PA, code sản phẩm, migration, CI, .env hoặc setting repo.
  - Chưa kiểm: PA4 đã điền, board Jira trực tiếp, Claude /context, G0, máy sạch Python 3.12/Node 22/PostgreSQL 15 và các biến thể Linux/macOS; cần review của người.
- ⚠ LỆCH PA: không phát sinh thay đổi baseline trong phiên tài liệu. Ghi riêng việc hướng dẫn local theo yêu cầu nhưng cloud vẫn là baseline, Python khác khuyến nghị slide, lịch sử peer review và phụ lục API chờ phê duyệt ở DEVIATIONS; không coi là đã duyệt.
- **Đề xuất issue mới:** Các mục cần nhóm xác nhận gắn nguồn/issue hiện có trong DEVIATIONS; không tạo lại issue hoặc thay trạng thái Jira.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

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
