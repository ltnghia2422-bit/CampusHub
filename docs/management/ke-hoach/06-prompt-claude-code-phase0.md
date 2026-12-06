# Prompt Phase 0 đã dùng

> **Lưu để truy vết, không chạy lại.** Các quyền xóa/tạo, đóng issue, nhánh và điều kiện dừng bên dưới chỉ thuộc lần giao việc lịch sử. Quy trình mới đọc [AGENTS](../../../AGENTS.md), [workflow](../../process/issue-workflow.md) và [STATUS](../../STATUS.md). Nội dung gốc được giữ nguyên bên dưới, không phải phê duyệt chung cho phiên mới.

Bạn là Engineering Lead thực thi Phase 0 (Repository & Engineering Foundation) cho CampusHub trong repo hiện tại. Làm trọn vẹn, tự quyết định kỹ thuật, chỉ dừng hỏi tôi ở các điểm DỪNG ghi bên dưới. Trả lời tôi bằng tiếng Việt.

## Bối cảnh (đã chốt, đừng bàn lại)
- CampusHub: web quản lý/đăng ký sự kiện miễn phí trong trường, MVP F01–F07. Quy trình Waterfall có phase gate; PA1–PA4 là baseline (PDF trong docs/). Stack: React 18/Vite/TS/Tailwind; FastAPI/Pydantic/SQLAlchemy/Alembic; PostgreSQL 15. Backend modular monolith phân lớp router→service→repository.
- Repo GitHub: ltnghia2422-bit/CampusHub. Tôi (TruongSn) có quyền write, KHÔNG có admin. 70 issue `CH-xxx` và 6 milestone M0–M5 đã tồn tại; đừng tạo lại.
- Kế hoạch và quyết định nằm trong docs/management/ke-hoach/: 00 tổng thể, 01 danh sách issue, 03 đề xuất Phase 0 (mục 3–9 là thiết kế đã duyệt), 04-AGENTS.md.draft (bản nháp quy tắc Agent), scripts/import/ (issues.json, create_github_issues.py, jira-import.csv).
- Bám slide và PA; chỗ nào làm khác phải nêu rõ trong báo cáo.

## Ràng buộc
- Chỉ làm Phase 0. KHÔNG làm tính năng sản phẩm, không làm CH-006 trở đi, không sửa PA, không đổi kiến trúc/công nghệ.
- Không push vào main, không force-push, không merge. Làm trên nhánh `chore/phase0`, chia commit hợp lý, mở MỘT PR vào main khi xong chặng B và cập nhật PR khi xong chặng C, D.
- Không cài Skill/MCP bên thứ ba. Thư viện mới ngoài danh sách (ruff, mypy, pytest, httpx, alembic, sqlalchemy, fastapi, pydantic, eslint, prettier, typescript, vitest, @testing-library/*, tailwind, vite, react) phải ghi lý do trong PR.
- Không tuyên bố hoàn thành khi chưa có bằng chứng (kết quả lệnh thật). Lệnh nào không chạy được thì nói thẳng.
- Ghi docs/ai-usage/AI-LOG.md trung thực cho phiên này (công cụ, việc được giao, kết quả, cách kiểm chứng); để trống ô "Thành viên kiểm tra và chỉnh sửa" cho tôi.

## Chặng 0 — Chuẩn bị
1. `git status`, `git remote -v`, `gh auth status`; xác nhận đang ở repo đúng, tạo nhánh `chore/phase0` từ main mới nhất.
2. Tạo issue P0: `python scripts/import/create_github_issues.py` (xem thử) rồi `--apply`. Script bỏ qua issue đã có; chỉ 9 issue P0-xx được tạo. Ghi lại số issue của P0-01…09.
3. Xóa file thừa từ workflow cũ (chưa commit hoặc không nằm trong kế hoạch mới): `.claude/` cũ, `AGENTS.md`/`CLAUDE.md` cũ ở gốc, `docs/management/01-ke-hoach-giai-doan-code.md`, `02-danh-sach-issue.md`, `03-prompt-pack-codex.md`, `04-tien-do-issue.md`, `docs/design/ui-gaps.md`, `scripts/export-pa.sh`, `scripts/create-github-issues.sh`, `scripts/import/create-github-issues.sh`, `.github/ISSUE_TEMPLATE/` cũ. GIỮ: `docs/ai-usage/AI-LOG.md` (bỏ entry AI-001 nói về script cũ, giữ khung), `.github/pull_request_template.md` (sẽ thay ở chặng A), mọi PDF PA, `Task_Asignment.md`, `readme.md`, `docs/management/ke-hoach/`, `scripts/import/`. Trước khi xóa, in danh sách thực tế sẽ xóa; chỉ xóa file nằm trong danh sách trên.
4. Sửa lỗi lệch PA đã biết: `back-end/app/auth/readme.md` ghi "gán MSSV khi đăng ký" — sai so với PA2 (FR-01/02: đăng ký công khai KHÔNG nhận MSSV, chỉ Admin gán). Sửa readme cho đúng PA2.

## Chặng A — Quy tắc và quy trình (P0-01…P0-04)
1. `.gitignore` (Python, Node, .env, IDE, build), `.editorconfig`, `.gitattributes` (eol=lf), `.env.example`.
2. `AGENTS.md` ở gốc từ `04-AGENTS.md.draft` (chỉnh theo thực tế repo, ≤150 dòng, ≤32 KiB). `CLAUDE.md` gốc: dòng `@AGENTS.md` + vài dòng riêng Claude Code. `back-end/AGENTS.md`, `front-end/AGENTS.md` ngắn (lệnh kiểm chứng, ranh giới module, quy ước test) và `CLAUDE.md` lồng chỉ import `@AGENTS.md`.
3. `docs/process/`: issue-workflow.md (10 bước và cổng, mục 7 của 03), definition-of-ready-done.md, handoff.md (mẫu comment bàn giao), blocker-protocol.md, change-request.md (quy trình đổi baseline theo PA1), review.md. `CONTRIBUTING.md` tóm tắt, `docs/adr/ADR-006-repo-workflow.md` theo mẫu ADR của PA3.
4. `.github/ISSUE_TEMPLATE/{task,defect,change-request}.md`, `.github/pull_request_template.md` (Closes #, FR/UC/TC, bảng AC↔bằng chứng, lệch PA, AI đã dùng, checklist OWASP khi chạm auth/SQL), `.github/CODEOWNERS` theo thư mục trong Task_Asignment.md.
Commit theo nhóm. Không dừng; làm tiếp chặng B.

## Chặng B — Skeleton và CI (CH-001, CH-002, CH-003, CH-004, P0-05)
1. Backend `back-end/`: `app/main.py` mount router rỗng cho 5 module + `/health`; `pyproject.toml` (ruff, mypy strict cho app/, pytest, coverage); `tests/{unit,integration}/` có 1 test mẫu cho /health; Alembic khởi tạo (chưa có bảng). Mỗi module giữ cấu trúc router.py/schemas.py/service.py/repository.py rỗng có docstring.
2. Frontend `front-end/`: Vite React TS + Tailwind + ESLint + Prettier + `tsc --noEmit` + Vitest + Testing Library; giữ nguyên các thư mục `src/{admin,auth,events,notifications,registrations,ui}`; 1 test mẫu.
3. `docker-compose.yml` (PostgreSQL 15), README viết đúng cách chạy backend/frontend/test (thử chạy thật các lệnh trong README).
4. `.github/workflows/ci.yml`: backend job (ruff check, ruff format --check, mypy, pytest + service PostgreSQL 15 + coverage báo cáo, không đặt ngưỡng %); frontend job (eslint, tsc, vitest, build); job chung: `pip-audit` và `npm audit` (cảnh báo, không chặn), `scripts/check_pr.py` (PR có `Closes #`, có dòng FR/UC, có mục bằng chứng, có cập nhật AI-LOG khi đổi mã). Ghim version action theo SHA hoặc major.
5. `.github/workflows/codeql.yml` và `.github/dependabot.yml` (pip, npm, github-actions).
6. `scripts/status.py` (stdlib + `gh`): in giai đoạn hiện tại, tiến độ theo milestone và epic, issue `blocked`, PR mở và trạng thái CI, việc kế tiếp theo phụ thuộc. `scripts/trace.py`: đọc FR Must trong PA2 (lấy danh sách FR từ file `docs/management/ke-hoach/01-danh-sach-issue.md` cột Truy vết) và báo FR nào chưa có issue. `scripts/check_pr.py`.
7. Chạy toàn bộ lệnh kiểm chứng cục bộ và dán kết quả. Push nhánh, mở PR "Phase 0", chờ CI; nếu đỏ thì sửa đến khi xanh. Kiểm chứng CI thật sự chặn: tạo nhánh thử cố ý làm hỏng lint, rồi type, rồi test, xác nhận từng cái làm CI đỏ, rồi bỏ nhánh thử.

## Chặng C — Tài liệu và công cụ Claude Code (P0-06, P0-07)
1. `docs/ARCHITECTURE.md` (bản đồ module ↔ CMP của PA3, ranh giới, cách chạy; trỏ PA3, không chép), `docs/TESTING.md` (lệnh, quy ước đặt tên `test_TC_xx_...`, ánh xạ mức test từ PA4), `docs/STATUS.md` (≤1 trang: giai đoạn, milestone, blocker, bước tiếp theo, bàn giao), `docs/traceability.md` (sinh từ trace.py).
2. `.claude/settings.json`: hook `PreToolUse` chặn sửa PDF/DOCX trong docs/, chặn ghi `.env`, chặn `git push --force` và push vào main; hook `SessionStart` in tóm tắt docs/STATUS.md. Kiểm chứng từng hook bằng thao tác thử.
3. `.claude/skills/{start-issue,finish-issue,pa-check,handoff}/SKILL.md`: vỏ mỏng, mỗi skill chỉ trỏ tới file trong docs/process và liệt kê lệnh; `disable-model-invocation: true` cho skill có tác dụng phụ. Không chép quy tắc đã có ở AGENTS.md.
Cập nhật PR, tiếp tục chặng D.

## Chặng D — Chạy thử và nghiệm thu G0 (P0-08)
1. Dùng quy trình mới làm thử đúng 10 bước trên issue CH-003 nếu chưa xong (hoặc một việc nhỏ tương đương): comment tóm tắt, comment kế hoạch, thực hiện, bảng AC↔bằng chứng, handoff. Ghi các chỗ vướng của quy trình và sửa AGENTS.md/docs/process.
2. Đối chiếu từng tiêu chí G0 (mục 9 của 03-de-xuat-nen-tang-phase0.md): ghi Đạt/Không đạt + bằng chứng. Các mục cần quyền admin (bảo vệ nhánh `main` bằng ruleset, secret scanning/push protection, bật Dependabot/CodeQL) hãy thử bằng `gh api`; nếu bị từ chối vì thiếu quyền thì chuẩn bị cho tôi một tin nhắn ngắn gửi Team Lead (Lưu Trọng Nghĩa) liệt kê chính xác các bước bấm trong Settings, kèm cấu hình ruleset cần chọn. Ghi các mục này là "chờ Team Lead".
3. Cập nhật `docs/STATUS.md`, AI-LOG, và comment/issue P0 tương ứng (gắn nhãn, đóng issue đã đạt bằng chứng; không đóng issue còn chờ Team Lead).

## Điểm DỪNG (chỉ dừng ở đây)
- Nếu `gh auth status` chưa đăng nhập hoặc không có quyền write: dừng và hướng dẫn tôi một lệnh duy nhất để sửa.
- Nếu danh sách file sẽ xóa ở Chặng 0 khác với danh sách trên: dừng và hỏi.
- Khi gặp mâu thuẫn giữa PA và slide hoặc giữa các PA mà không tự quyết được: dừng, nêu mục liên quan và 2 phương án.
- Cuối cùng: báo cáo kết quả.

## Báo cáo cuối (một lần, ngắn gọn)
Kết quả G0 (bảng Đạt/Không đạt), link PR, danh sách việc chờ Team Lead kèm tin nhắn gửi sẵn, chỗ khác slide/PA, quyết định kỹ thuật bạn đã tự đưa ra, và việc ngay sau G0 (CH-006, CH-007a, CH-011). Không nói "xong" cho mục nào chưa có bằng chứng.
