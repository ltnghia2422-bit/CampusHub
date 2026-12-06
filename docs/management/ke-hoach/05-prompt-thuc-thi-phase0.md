# Prompt thực thi Phase 0 (giao cho Claude Code hoặc Codex)

> **Prompt lịch sử, không chạy lại.** Phase 0 đã được thực thi một phần qua PR #80. Các điểm dừng, lệnh xóa/tạo và quyền trong prompt chỉ thuộc lần giao việc đó. Việc mới theo [workflow](../../process/issue-workflow.md), [AGENTS](../../../AGENTS.md) và [STATUS](../../STATUS.md).

Cách dùng: chép thư mục `ke-hoach-code/` vào repo (ví dụ `docs/management/ke-hoach/`), mở Agent ở gốc repo, dán prompt dưới đây. Prompt chia **4 chặng, mỗi chặng dừng chờ duyệt** để bạn kiểm tra, tránh Agent làm một mạch rồi báo xong.

```
Bạn là Engineering Lead thực thi Phase 0 (Repository & Engineering Foundation) cho CampusHub.

NGUỒN BẮT BUỘC ĐỌC TRƯỚC
- docs/management/ke-hoach/03-de-xuat-nen-tang-phase0.md (đề xuất đã duyệt: mục 3–9)
- docs/management/ke-hoach/04-AGENTS.md.draft (bản nháp quy tắc Agent)
- docs/PA1…PA3 (PDF trong docs/), Task_Asignment.md, readme.md
- GitHub issues: P0 gồm CH-001, CH-002, CH-003, CH-004, CH-005 và các issue P0-xx (nếu chưa tồn tại thì liệt kê và hỏi tôi trước khi tạo).

RÀNG BUỘC
- Chỉ làm Phase 0. KHÔNG làm tính năng sản phẩm (không CH-006 trở đi), không đổi PA, không tạo lại danh sách issue, không đổi quyết định kiến trúc/công nghệ của PA3.
- Bám slide và PA; chỗ nào khác phải ghi rõ trong báo cáo.
- Không push vào main, không force-push, không merge. Làm trên nhánh chore/phase0-<chặng>, mỗi chặng một PR nhỏ.
- Không cài Skill/MCP bên thứ ba. Không thêm thư viện ngoài danh sách trong mục 5 đề xuất mà không ghi lý do.
- Không tuyên bố hoàn thành nếu chưa có bằng chứng (kết quả lệnh thật, CI, ảnh chụp). Lệnh nào không chạy được thì nói thẳng.
- Ghi AI-LOG trung thực cho từng chặng.

CHẶNG A — Dọn dẹp và quy tắc (P0-01…P0-04)
1. Liệt kê file thừa từ workflow cũ (.claude/ cũ, AGENTS.md/CLAUDE.md cũ, docs/management/01–04, scripts cũ…), chỉ xóa file tôi đã xác nhận.
2. Tạo .gitignore, .editorconfig, .gitattributes, .env.example.
3. Viết AGENTS.md từ bản nháp (điều chỉnh theo thực tế repo, ≤150 dòng), CLAUDE.md (import @AGENTS.md + ghi chú riêng Claude), AGENTS.md/CLAUDE.md lồng trong back-end/ và front-end/.
4. Viết docs/process/{issue-workflow,definition-of-ready-done,handoff,blocker-protocol,change-request,review}.md, CONTRIBUTING.md, docs/adr/ADR-006-repo-workflow.md.
5. Template issue (task, defect, change-request), PR template (Closes, FR/UC/TC, bảng AC↔bằng chứng, lệch PA, AI, OWASP), CODEOWNERS.
DỪNG: báo cáo file đã tạo, chỗ lệch slide/PA, và chờ tôi duyệt.

CHẶNG B — Skeleton và CI (CH-001…CH-004, P0-05)
1. Skeleton backend (FastAPI, /health, ruff, mypy strict, pytest, pyproject), skeleton frontend (Vite React TS Tailwind, eslint, prettier, tsc, vitest), docker-compose PostgreSQL 15, README chạy được.
2. CI GitHub Actions với đủ gates ở mục 3.5; kiểm chứng bằng cách cố ý làm hỏng từng gate rồi hoàn nguyên (ghi lại log).
3. scripts/check_pr.py, scripts/status.py, scripts/trace.py (stdlib + gh CLI).
DỪNG: nộp PR, kết quả CI, chờ tôi duyệt.

CHẶNG C — Tài liệu và công cụ Claude (P0-06, P0-07)
1. docs/ARCHITECTURE.md, TESTING.md, STATUS.md, traceability.md (bản đầu, phủ FR Must từ PA2).
2. .claude/settings.json (hooks tối thiểu ở mục 4.4) và skills mỏng start-issue, finish-issue, pa-check, handoff trỏ tới docs/process.
DỪNG: chờ duyệt.

CHẶNG D — Chạy thử và nghiệm thu (P0-08, G0)
1. Chọn một issue nhỏ đã được tôi duyệt, chạy đủ 10 bước quy trình. Báo cáo khoảng trống của AGENTS.md/process và đề xuất sửa.
2. Đối chiếu từng mục tiêu chí nghiệm thu G0 (mục 9), điền kết quả: Đạt/Không đạt + bằng chứng.
Kết thúc: báo cáo G0, danh sách việc người phải làm (bảo vệ nhánh, bật CodeQL/Dependabot/secret scanning cần admin).

ĐỊNH DẠNG BÁO CÁO MỖI CHẶNG: việc đã làm; bằng chứng; chỗ khác slide/PA; quyết định bạn đã tự đưa ra và lý do; việc còn lại; câu hỏi cho tôi.
```
