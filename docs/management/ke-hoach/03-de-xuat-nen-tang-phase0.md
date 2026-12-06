# CampusHub — Đề xuất Repository Engineering Foundation (Phase 0)

> **Tài liệu lịch sử, không phải hướng dẫn chạy hiện tại.** Giữ nguyên nội dung đề xuất ngày 2026-12-05, gồm tiêu chí G0 ở §9. Số liệu repo, cloud và công cụ bên dưới phản ánh thời điểm soạn. Đọc [STATUS](../../STATUS.md), [workflow](../../process/issue-workflow.md) và [DEVIATIONS](../../DEVIATIONS.md) trước khi làm việc. Không coi các mục Proposed là đã được nhóm phê duyệt.

Ngày: 2026-12-05. Vai trò: Software Architect / Engineering Lead / Project Manager. Trạng thái: **đề xuất, chờ duyệt**. Chưa đổi gì trong repo.
Quy ước nguồn: **[Slide n]** từ slide; **[PAx]** từ PA; **[Docs]** từ tài liệu chính thức của công cụ (đã đọc ngày 2026-12-05); **[Đề xuất]** là quyết định của tôi, slide không nói.

---

## 1. Hiện trạng

**Sản phẩm và phương pháp.** CampusHub: web quản lý và đăng ký sự kiện miễn phí trong trường, MVP F01–F07 [PA2]. Quy trình **Waterfall** có phase gate PA1–PA5, mỗi PA thành baseline; sửa baseline phải qua phân tích tác động, biểu quyết đa số và PR vào `docs/` [Slide 00, PA1]. Stack và kiến trúc đã chốt: React 18/Vite/TS/Tailwind, FastAPI/Pydantic/SQLAlchemy, PostgreSQL 15, Vercel/Render/Neon; modular monolith phân lớp; khóa dòng sự kiện, thông báo trong cùng giao dịch, tác vụ S−72h hai cách kích hoạt [PA3 ADR-001…005]. PA4 đã viết (154 test case; pytest+HTTPX trên PostgreSQL thật, Playwright, k6). PA5 chưa viết (TBD).

**Repo `ltnghia2422-bit/CampusHub` (remote).** Chỉ có commit `v0.1`: `readme.md`, `Task_Asignment.md`, PDF PA1–PA3, và khung `back-end/app/*`, `front-end/src/*` toàn `readme.md`. **Không có**: code, CI, template, quy tắc Agent, tài liệu kỹ thuật, bảo vệ nhánh, quét bảo mật. Tài khoản của bạn có quyền write nhưng không phải admin.

**Máy bạn (local).** Có thêm file rác chưa commit từ workflow cũ (`.claude/`, `AGENTS.md`, `CLAUDE.md`, `docs/management/01–04`, script 37 issue…). Phase 0 bỏ hết và thay bằng bộ mới, vì bộ cũ bám backlog `ISSUE-xx` đã bị thay.

**Issues.** 70 issue `CH-xxx` + 6 milestone M0–M5 đã tạo trên GitHub (đã kiểm: 70 issue). Jira: 10 Epic (SCRUM-46…55) đã tạo; 70 Task chưa nhập (CSV sẵn). Jira chỉ có trạng thái To Do / In Progress / In Review / Done.

**Phát hiện then chốt:** PA1 (WBS 1.4.4) đã yêu cầu *skeleton React/FastAPI và GitHub Actions CI chạy được* ngay ở phase PA4, và WBS 1.6.2 yêu cầu branch protection cùng PR peer review. Vậy Phase 0 **không phải việc phát sinh**, mà là thực hiện đúng PA1 với phần quy tắc cho Agent bổ sung.

---

## 2. Thành phần nền tảng còn thiếu (gap)

| # | Thiếu | Hậu quả nếu bỏ | Mức |
|---|---|---|---|
| G1 | Quy tắc cho Agent (một nguồn) | Mỗi Agent tự suy diễn, lệch kiến trúc, mở rộng phạm vi | Bắt buộc |
| G2 | CI + quality gates | Code hỏng lọt vào `main` [Slide 08: CI chạy build, test, static analysis trên mỗi PR] | Bắt buộc |
| G3 | Branch protection, PR template, CODEOWNERS | Không có peer review thật [PA1 1.6.2] | Bắt buộc |
| G4 | Skeleton + tooling (ruff, mypy, pytest, eslint, tsc, vitest, Alembic) | Không có chỗ để test; Python thiếu kiểu tĩnh (xem 3.5) | Bắt buộc |
| G5 | Quy trình Issue → PR → đóng, DoR/DoD, bằng chứng kiểm chứng | "Agent báo xong" không kiểm chứng được | Bắt buộc |
| G6 | `STATUS.md` + script trạng thái | Bạn và Agent kế tiếp không biết đang ở đâu | Bắt buộc |
| G7 | Truy vết FR→Issue→PR→TC | Không chứng minh đúng PA | Bắt buộc |
| G8 | ADR cho quyết định mới, `ARCHITECTURE.md`, `TESTING.md` | Quyết định mất dấu, test lệch PA4 | Nên có |
| G9 | Bảo mật nền: quét secret, audit phụ thuộc, CodeQL, Dependabot | Lộ khóa, lỗ hổng chuỗi cung ứng (OWASP A03 mới 2025) [Slide 09] | Nên có |
| G10 | AI-LOG theo quy định môn | Mất điểm tính toàn vẹn học thuật [Slide 00] | Bắt buộc |
| G11 | Đồng bộ Jira với GitHub | Hai nơi lệch nhau | Nên có |

Không đề xuất: ROADMAP riêng (milestone GitHub đã là roadmap), DEVELOPMENT.md riêng (gộp vào README), SonarQube, Nx/Turborepo, Jira Automation phức tạp. Lý do: thêm chi phí duy trì mà lợi ích không đáng với nhóm 5 người trong vài tuần.

---

## 3. Mô hình tổ chức và vận hành repository

### 3.1 Tính nhất quán với Waterfall
Phase 0 và toàn bộ giai đoạn code nằm trong phase "Implementation" của waterfall. Bên trong phase, nhóm làm theo milestone M0–M5 (mỗi milestone là một bản chạy được), nhưng **không đổi yêu cầu/thiết kế đã baseline** nếu chưa qua quy trình thay đổi. Các thực hành kỹ thuật (CI, refactoring, coding standard, review thường xuyên) đều xuất hiện trong slide 02 (nhóm thực hành XP) và slide 08/09, nên không mâu thuẫn Waterfall [Slide 02, 08, 09].

### 3.2 Cấu trúc thư mục [Đề xuất, mở rộng khung hiện có]
```
back-end/{app/{core,models,auth,events,registrations,notifications}, alembic/, tests/{unit,integration}, pyproject.toml, AGENTS.md}
front-end/{src/..., tests/, AGENTS.md}
e2e/            # Playwright [PA4]
perf/           # k6 [PA4]
docs/{PA1-3 PDF, ARCHITECTURE.md, TESTING.md, STATUS.md, traceability.md, process/, adr/, ai-usage/AI-LOG.md, management/weekly/}
scripts/{status.py, trace.py, check_pr.py}
.github/{workflows/, ISSUE_TEMPLATE/, pull_request_template.md, CODEOWNERS, dependabot.yml}
AGENTS.md  CLAUDE.md  CONTRIBUTING.md  README.md  docker-compose.yml  .env.example
```
Ranh giới kiến trúc (thành quy tắc kiểm tra được): router chỉ gọi service; service chỉ truy cập DB qua repository; module chỉ gọi module khác qua service công khai; không logic nghiệp vụ trong router hay component React; mọi thay đổi sức chứa dùng khóa dòng sự kiện; thông báo ghi trong giao dịch của người gọi [PA3 ADR-002, ADR-004].

### 3.3 Git workflow [Đề xuất; PA1 chỉ yêu cầu `main` được bảo vệ và PR peer review]
- Trunk-based: nhánh ngắn từ `main`, tên `feat|fix|test|docs|chore/CH-<số>-<mô-tả>` (khóa Jira nằm trong thân PR và issue).
- Commit: Conventional Commits, tiếng Anh ngắn, thân tiếng Việt tùy chọn; commit cuối có `Refs #<issue>`.
- Một issue = một PR; PR ≤ ~400 dòng đổi nếu có thể, lớn hơn thì tách [Slide 08: review nhẹ, liên tục].
- `main`: cấm push thẳng và force-push; cần CI xanh + 1 approval từ **người khác tác giả**; squash merge; xóa nhánh sau merge.
- Agent không bao giờ merge và không push vào `main`.

### 3.4 Chiến lược kiểm thử (bám PA4 và slide 08)
| Mức | Công cụ | Chạy ở đâu | Ghi chú |
|---|---|---|---|
| Unit | pytest + `Clock` giả lập; Vitest | mỗi PR | Phủ nhánh quyết định quan trọng (quyền, hạn, sức chứa) |
| Integration | pytest + HTTPX + **PostgreSQL thật** (service container) | mỗi PR | SQLite không chấp nhận [PA4] |
| System | Playwright | PR vào `main` hoặc nightly | ≥2 UC × 2 kịch bản [PA1 1.5.6] |
| Hiệu năng | k6 | thủ công khi có dữ liệu demo | P95 ≤ 1s [PA2 NFR-01] |
| Hồi quy | chạy lại toàn bộ unit/integration mỗi PR | CI | Slide 08 "change-related testing" |
Phủ mã: CI báo cáo statement/branch coverage nhưng **không đặt ngưỡng % cứng**, vì PA4 nêu phần trăm một mình không chứng minh đúng nghiệp vụ; reviewer kiểm các nhánh quan trọng theo PR template.

### 3.5 Quality gates trong CI (mỗi PR; bắt buộc xanh mới merge)
Backend: `ruff check`, `ruff format --check`, `mypy` (strict cho `app/`), `pytest` có PostgreSQL + coverage. Frontend: `eslint`, `tsc --noEmit`, `vitest`, `vite build`. Chung: quét secret (GitHub secret scanning/push protection, miễn phí cho repo công khai), `pip-audit` và `npm audit` (cảnh báo), CodeQL, kiểm tra PR (`scripts/check_pr.py`: có `Closes #`, có dòng FR/UC, có mục kiểm chứng, có cập nhật AI-LOG khi đổi mã). Từ khi có migration: `alembic upgrade head` rồi `downgrade` trên DB trống [Slide 07: schema quản lý bằng migration trong Git].
Về điểm khác slide: slide 09 khuyên ngôn ngữ có kiểu tĩnh, Python chỉ nên dùng cho code không production. PA đã chọn Python; bù bằng type hints bắt buộc và `mypy` strict, ghi vào PA5 mục sai khác.

### 3.6 Bảo mật và cấu hình
`.env` không bao giờ commit, chỉ `.env.example`; secret của CI/Render/Vercel/Neon nằm ở kho secret tương ứng; Dependabot cho pip/npm/actions; checklist OWASP Top 10:2025 trong PR template cho issue chạm xác thực/phân quyền/SQL [Slide 09].

### 3.7 Phụ thuộc, rủi ro, blocker
Phụ thuộc ghi trong thân issue (`Phụ thuộc: #…`); Agent kiểm tra các issue đó đã đóng trước khi làm. Blocker: gắn nhãn `blocked`, comment nêu đang chờ gì và từ ai, rồi dừng (không tự đi vòng). Rủi ro: bảng rủi ro nằm trong tuần báo cáo, cập nhật ở họp tuần [Slide 03, 00].

### 3.8 Nghiệm thu giai đoạn
Mỗi milestone có cổng riêng: toàn bộ issue của milestone đóng, CI xanh trên `main`, chạy được kịch bản demo của milestone, ma trận truy vết không có FR Must chưa phủ, không có lỗi Critical/High mở, STATUS cập nhật, gắn tag `m<n>` (tag cuối `v1.0.0`) [PA4 exit criteria; PA1].

---

## 4. Hệ thống quy tắc cho AI Agents

### 4.1 Cơ chế của từng công cụ [Docs]
- **Claude Code**: đọc `CLAUDE.md`; chỉ đọc `AGENTS.md` khi **không** có `CLAUDE.md`. Nếu cả hai tồn tại thì chỉ nạp `CLAUDE.md`, nên phải dùng `@AGENTS.md` để import. Khuyến nghị mỗi file dưới 200 dòng; quy trình nhiều bước nên là skill hoặc rule theo đường dẫn. Hooks (`PreToolUse` chặn được bằng exit code 2, `SessionStart`, `Stop`…) cấu hình trong `.claude/settings.json`; skills ở `.claude/skills/<tên>/SKILL.md`, có `disable-model-invocation` cho việc có tác dụng phụ.
- **Codex**: đọc `AGENTS.md` từ gốc repo xuống thư mục làm việc, ghép từ ngoài vào trong, file gần hơn ghi đè; giới hạn mặc định 32 KiB; cấu hình bổ sung tên file qua `project_doc_fallback_filenames`.
- Chưa xác minh được trang chính thức về vị trí skill của Codex, nên **không dựa vào skill cho Codex**.

### 4.2 Thiết kế: một nguồn, không trùng
```
AGENTS.md                ← NGUỒN DUY NHẤT của quy tắc (≤ ~150 dòng, cả hai Agent đọc)
CLAUDE.md                ← 3 dòng: @AGENTS.md + ghi chú riêng Claude (skills/hooks)
back-end/AGENTS.md       ← quy tắc riêng backend (ngắn); back-end/CLAUDE.md = @AGENTS.md
front-end/AGENTS.md      ← tương tự cho frontend
docs/process/*.md        ← quy trình chi tiết (start-issue, finish-issue, handoff, blocker, review). Cả hai Agent đọc theo yêu cầu trong AGENTS.md
.claude/skills/*         ← vỏ mỏng gọi tới docs/process/* (không chép lại nội dung) — chỉ tiện cho Claude
```
Hệ quả: sửa quy trình ở **một chỗ** (`docs/process`); Codex không phụ thuộc skill; Claude có lệnh tắt. CI là điểm thực thi chung vì hook chỉ có ở Claude.

### 4.3 Nội dung quy tắc: xem `04-AGENTS.md.draft` (bản nháp đầy đủ)
Gồm: mục tiêu và thứ tự nguồn sự thật (PA2 > PA3 > PA4 > nội dung issue > code), danh sách đọc trước khi bắt đầu, được/không được làm, cổng lập kế hoạch, ranh giới kiến trúc, lệnh kiểm chứng, định nghĩa "xong" bằng bằng chứng, xử lý blocker/mâu thuẫn, bàn giao, AI-LOG trung thực.

### 4.4 Hooks cho Claude Code (tối thiểu, xác định, dễ hiểu)
1. `PreToolUse` chặn sửa PDF/DOCX baseline trong `docs/`, chặn ghi `.env`, chặn `git push --force` và push vào `main`.
2. `SessionStart` nạp tóm tắt từ `docs/STATUS.md` (giúp Agent mới có ngữ cảnh sau khi nén hội thoại).
3. Không dùng `Stop` hook cứng; việc "đã ghi AI-LOG" kiểm ở CI cho cả hai Agent.

---

## 5. Công cụ và Skills được chọn

| Công cụ | Giải quyết | Giai đoạn | Cách Agent dùng | Quyết định | Chi phí / rủi ro |
|---|---|---|---|---|---|
| GitHub Actions | CI, quality gates, cron S−72h | Phase 0 trở đi | Agent chạy lệnh tương đương cục bộ rồi đọc kết quả CI qua `gh` | **Dùng** (PA1 đã chọn) | Phút CI miễn phí cho repo công khai |
| Ruff + mypy | Lint, format, kiểu tĩnh cho Python | Phase 0 | Chạy trước mỗi commit | **Dùng** | Cấu hình strict cần chỉnh một lần |
| pytest + HTTPX + PostgreSQL service | Unit/integration theo PA4 | Từ M1 | Viết test cùng code | **Dùng** | CI chậm hơn chút |
| ESLint + Prettier + `tsc` + Vitest + Testing Library | Chất lượng frontend | Phase 0 | như trên | **Dùng** | – |
| Playwright | System test | M4 | Viết kịch bản E2E | **Dùng** (PA4) | Cần dữ liệu seed |
| k6 | P95 | M4 | chạy theo P01–P08 | **Dùng** (PA4) | – |
| Alembic | Migration | M0 | Tạo/kiểm migration | **Dùng** | – |
| Dependabot + CodeQL + secret scanning | Phụ thuộc, lỗ hổng, lộ khóa | Phase 0 | Chỉ đọc cảnh báo | **Dùng** | Cần quyền admin repo (Team Lead) |
| `gh` CLI | Issue/PR/CI từ terminal | mọi lúc | Agent đọc/ghi issue, PR | **Dùng** (đã hoạt động) | Ghi cần quyền |
| Atlassian MCP (đã nối) | Đồng bộ trạng thái Jira | Cuối mỗi issue, họp tuần | Claude cập nhật Jira khi bạn đồng ý | **Dùng** cho Claude; Codex không cần | Chỉ làm khi được yêu cầu |
| Hooks của Claude Code | Chặn thao tác nguy hiểm | Phase 0 | Tự chạy | **Dùng, tối thiểu** | Nhiều hook làm phiền |
| Skills tự viết (start-issue, finish-issue, pa-check, handoff) | Lệnh tắt cho quy trình | Phase 0 | Gọi `/…` | **Dùng**, vỏ mỏng | Tránh chép quy tắc hai nơi |
| pre-commit framework | Chặn lỗi trước commit | Tùy chọn | – | **Tùy chọn** (bỏ nếu thấy rườm) | Thêm bước cài |
| Playwright MCP / Context7 MCP / skill bên thứ ba | UI tự kiểm, tài liệu thư viện mới | – | – | **Chưa dùng**: tôi chưa xác minh được nguồn chính thức hiện hành; xem lại ở M2 nếu thấy nhu cầu | Rủi ro chuỗi cung ứng |
| SonarQube, Nx/Turborepo | – | – | – | **Không dùng** | Quá nặng |

---

## 6. Hệ thống tài liệu

| File | Mục đích | Chủ cập nhật | Quan hệ |
|---|---|---|---|
| `README.md` | Giới thiệu, cách chạy/build/test (gộp DEVELOPMENT) [PA5 yêu cầu README giải thích build/run] | Người đổi cách chạy | Trỏ tới CONTRIBUTING, ARCHITECTURE |
| `AGENTS.md` (+2 lồng) | Quy tắc cho Agent | Team Lead duyệt mọi thay đổi | `CLAUDE.md` import; trỏ tới `docs/process` |
| `CONTRIBUTING.md` | Quy trình cho người: nhánh, commit, PR, review, DoR/DoD | Team Lead | Tóm tắt `docs/process` |
| `docs/process/` | Quy trình chi tiết đầy đủ (nguồn duy nhất của quy trình) | Team Lead | Agent và người cùng đọc |
| `docs/ARCHITECTURE.md` | Bản đồ triển khai: module ↔ CMP, ranh giới, cách chạy (không chép PA3) | Người đổi cấu trúc | Trỏ PA3 |
| `docs/TESTING.md` | Lệnh test, quy ước đặt tên TC, ánh xạ mức test (từ PA4) | Người viết test | Trỏ PA4 |
| `docs/STATUS.md` | Ảnh chụp trạng thái: giai đoạn, milestone, blocker, bước tiếp theo, việc bàn giao. ≤1 trang | **Cuối mỗi PR** | Sinh phần số liệu bằng `scripts/status.py` |
| `docs/traceability.md` | FR/UC → issue → PR → TC → trạng thái | Sinh bằng `scripts/trace.py`, người rà | Chứng minh đúng PA |
| `docs/adr/` | ADR mới (PA3 đã có ADR-001…005; bắt đầu ADR-006 = quy trình repo) | Người ra quyết định | Trỏ PA3 |
| `docs/ai-usage/AI-LOG.md` | AI-LOG trung thực: công cụ, giao việc gì, kết quả, cách kiểm chứng, sửa gì [Slide 00] | Người điều khiển Agent | CI kiểm có cập nhật |
| `docs/management/weekly/` | Báo cáo tuần tuần 2–10 [Slide 00] | Team Lead | – |
| `.github/*` | Template issue/PR, workflows, CODEOWNERS, Dependabot | Team Lead | – |
Nguyên tắc chống trùng: một thông tin một chỗ. Quy tắc → AGENTS.md. Quy trình → `docs/process`. Yêu cầu và thiết kế → PA (không chép). Trạng thái → STATUS + GitHub/Jira.

---

## 7. Quy trình xuyên suốt cho một issue

| Bước | Việc | Cổng (không qua thì dừng) |
|---|---|---|
| 1 Chọn | Lấy issue `Ready`: phụ thuộc đã đóng, có AC, có FR/UC, không `blocked` | DoR đạt |
| 2 Đọc | `STATUS.md` → issue → FR/UC/BR/NFR trong PA2 → thiết kế PA3 → TC PA4 → `ARCHITECTURE.md` mục liên quan | Tóm tắt phạm vi viết trong comment |
| 3 Kế hoạch | Comment kế hoạch (file, test, rủi ro). **Issue cỡ L, hoặc chạm xác thực/đồng thời/giao dịch: chờ người duyệt kế hoạch** | Người duyệt (nếu thuộc diện) |
| 4 Triển khai | Nhánh riêng, viết test cùng code, đúng ranh giới kiến trúc, không mở rộng phạm vi (việc phát sinh → đề xuất issue mới) | – |
| 5 Kiểm thử | Chạy lệnh trong AGENTS.md, dán kết quả thật | Mọi lệnh xanh |
| 6 Tự rà | Đối chiếu từng AC với bằng chứng; đối chiếu PA; checklist bảo mật | Bảng AC↔bằng chứng đầy đủ |
| 7 PR | Theo template: Closes, FR/UC/TC, bằng chứng, chỗ lệch PA, AI | CI xanh |
| 8 Review | Người khác duyệt (Agent chỉ hỗ trợ pre-review) | 1 approval |
| 9 Merge | Người merge (squash) | – |
| 10 Đóng | Đóng issue, cập nhật STATUS, AI-LOG, Jira, ghi **handoff** (đã làm gì, quyết định, còn gì, bước tiếp theo, bẫy cần tránh) | Handoff có trong comment |
Khi gặp mâu thuẫn yêu cầu, lỗi test không tự sửa được, hoặc thiếu thông tin: dừng, nêu bằng chứng, gắn `blocked` hoặc `needs-design-change`, không đoán.

**Bạn nhìn thấy gì (quản lý):** `python scripts/status.py` in giai đoạn hiện tại, tiến độ theo milestone/epic, issue bị chặn, PR đang mở và CI, FR Must chưa phủ, danh sách việc kế tiếp theo phụ thuộc; kèm `docs/STATUS.md`. Agent không tự khẳng định hoàn thành: PR luôn có bảng AC↔bằng chứng và kết quả CI.

---

## 8. Phase 0 — Repository & Engineering Foundation

**Mục tiêu.** Có repo chạy được, kiểm soát được và an toàn để giao issue cho Agent mà vẫn kiểm chứng được.
**Quan hệ với kế hoạch cũ.** Không tạo lại 70 issue. Phase 0 gồm 5 issue sẵn có (CH-001…005) và thêm 9 issue mới `P0-xx` (nhãn `phase:0`). Mọi issue còn lại của M0 (CH-006…013) và các milestone sau chỉ bắt đầu sau cổng G0.

| ID | Việc | Deliverable | Phụ thuộc | Chủ đề xuất | Cỡ |
|---|---|---|---|---|---|
| P0-01 | Dọn file rác từ workflow cũ; chốt `.gitignore`, `.editorconfig`, `.gitattributes` (LF), `.env.example` | Repo sạch, commit đầu của Phase 0 | – | Sơn | S |
| P0-02 | Viết `AGENTS.md`, `CLAUDE.md`, 2 file lồng | Theo bản nháp `04`; `/context` của Claude xác nhận nạp được | P0-01 | Sơn | M |
| P0-03 | `docs/process/*`, `CONTRIBUTING.md`, ADR-006 | Quy trình mục 7 thành văn, DoR/DoD | P0-02 | Sơn, Lưu duyệt | M |
| P0-04 | Template issue (task, defect, change-request), PR template, CODEOWNERS | Template kèm FR/UC/TC, bảng AC↔bằng chứng, checklist AI/OWASP | P0-03 | Sơn | S |
| CH-001 | Skeleton backend + ruff/mypy/pytest | `/health` 200, lệnh lint/type/test chạy | P0-01 | Sơn | M |
| CH-002 | Skeleton frontend + eslint/tsc/vitest | build/lint/test chạy | P0-01 | Quân | M |
| CH-003 | docker-compose PostgreSQL + README chạy | `docker compose up` có DB | CH-001 | Sơn | S |
| CH-004 | CI GitHub Actions + gates mục 3.5 | CI xanh trên PR thử; PostgreSQL service | CH-001,002,003 | Sơn | M |
| P0-05 | `scripts/check_pr.py`, `status.py`, `trace.py` | Chạy được trên repo hiện tại | CH-004 | Sơn | M |
| CH-005 | Bảo vệ `main` (ruleset), bật secret scanning/push protection, Dependabot, CodeQL | Cấu hình đúng; thử push thẳng bị chặn | CH-004 | **Lưu (admin)** | S |
| P0-06 | `ARCHITECTURE.md`, `TESTING.md`, `STATUS.md` khởi tạo, `traceability.md` bản đầu | Có nội dung thật, trỏ PA | CH-001,002 | Sơn | M |
| P0-07 | Claude Code: `.claude/settings.json` hooks + skills mỏng | Hook chặn đúng; skill gọi docs/process | P0-03 | Sơn | M |
| P0-08 | Chạy thử toàn quy trình trên một issue nhỏ bằng **cả Claude Code và Codex** (gợi ý: CH-003 làm bằng một Agent, review bằng Agent kia) | Báo cáo khoảng trống; sửa AGENTS.md | P0-02…07, CH-004 | Sơn | M |
| P0-09 | Nhập Jira CSV, điền khóa Jira vào issue, thiết lập bộ lọc/board | 70 Task trong Jira có Epic cha | – (làm song song) | Sơn | S |
Ước lượng tổng ≈ 30–40 giờ công; Sơn gánh phần lớn nên cần Lưu làm CH-005 và Quân làm CH-002.

**Thứ tự:** P0-01 → P0-02 → P0-03 → (P0-04, CH-001/002 song song) → CH-003 → CH-004 → (P0-05, CH-005, P0-06, P0-07 song song) → P0-08 → cổng G0. P0-09 chạy song song bất cứ lúc nào.

---

## 9. Tiêu chí nghiệm thu Phase 0 (cổng G0)

- [ ] `main` đã bảo vệ: thử push thẳng bị từ chối; PR cần CI xanh và 1 approval từ người khác.
- [ ] CI chạy đủ gates mục 3.5 trên một PR thử và xanh; cố ý làm hỏng lint/test/type thì CI đỏ.
- [ ] `docker compose up` + lệnh trong README chạy được cả backend lẫn frontend trên máy sạch (một thành viên khác tự làm theo README).
- [ ] `AGENTS.md` ≤ 32 KiB và `CLAUDE.md` nạp được `AGENTS.md` (kiểm bằng `/context`); không có quy tắc mâu thuẫn hoặc trùng giữa các file.
- [ ] Đã chạy trọn một issue nhỏ qua đủ 10 bước bằng Claude Code và một bằng Codex (hoặc review chéo), PR có bảng AC↔bằng chứng; mọi khoảng trống đã sửa vào AGENTS.md/process.
- [ ] `scripts/status.py` in được giai đoạn, tiến độ milestone, blocker; `traceability.md` liệt kê FR Must và trạng thái phủ.
- [ ] Mọi file tài liệu ở mục 6 tồn tại với nội dung thật, không còn file rác từ workflow cũ.
- [ ] Secret scanning, Dependabot, CodeQL bật; không có secret trong lịch sử.
- [ ] Jira: 70 Task đã nhập với Epic cha; GitHub issue có khóa Jira.
- [ ] AI-LOG có mục cho toàn bộ việc AI đã làm trong Phase 0, do người điền phần kiểm chứng.
Đạt G0 mới được bắt đầu CH-006, CH-007a và các issue sản phẩm. G0 do Sơn xác nhận, Lưu ký.

---

## 10. Quyết định đã chốt và việc cần người

**Đã quyết (có lý do ở trên):** một nguồn AGENTS.md + CLAUDE.md import; quy trình ở `docs/process`; CI là điểm thực thi chung; không đặt ngưỡng % coverage; Python giữ nguyên kèm mypy strict; không cài skill/MCP bên thứ ba lúc này; không thêm tầng quản lý nào ngoài Jira (trạng thái) và GitHub (mã).
**Cần người (không thay được):** (1) Lưu bật ruleset và các tính năng bảo mật vì cần quyền admin; (2) Lưu xác nhận bản nhập Jira và việc đổi cấu hình AGENTS.md; (3) Sơn xóa file rác trên máy (script PowerShell đã gửi); (4) cho tôi biết nếu muốn bỏ Codex (nếu chỉ dùng Claude Code, hệ thống đơn giản hơn nhưng vẫn giữ nguyên thiết kế này).
**Chưa xác minh:** vị trí skill của Codex; nguồn skill/MCP bên thứ ba; Jira đã cài app GitHub for Jira chưa.
