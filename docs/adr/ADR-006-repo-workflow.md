# ADR-006: Repository workflow and engineering foundation

Ghi chú rà soát 2026-12-06: giữ trạng thái **Proposed**, chưa tìm thấy bằng chứng phê duyệt đầy đủ của Team Lead. Quy trình đang được hướng dẫn ở [issue-workflow](../process/issue-workflow.md); lịch sử merge và điểm cần xác nhận ở [DEVIATIONS](../DEVIATIONS.md). Việc tài liệu/code đã được merge không tự thay cho phê duyệt quyết định.

Nối tiếp ADR-001…005 trong PA3 §3.

| Field | Record |
|---|---|
| ADR | ADR-006: Repository workflow and engineering foundation |
| Status | Proposed (Phase 0; chờ Team Lead duyệt qua PR) |
| Context | PA1 yêu cầu `main` được bảo vệ, PR có peer review, CI và Conventional Commits. Nhóm 5 người dùng AI Agent (Claude Code, Codex) nên cần một bộ quy tắc chung và bằng chứng kiểm được. |
| Decision | Trunk-based với nhánh ngắn; một issue một PR; squash merge. `AGENTS.md` là nguồn quy tắc duy nhất, `CLAUDE.md` import. Quy trình ở `docs/process/`. CI là điểm thực thi chung; hook Claude Code chỉ là hàng rào phụ. |
| Alternatives considered | Git Flow (nhiều nhánh dài, nặng với thời gian ngắn); quy tắc riêng cho từng công cụ (dễ lệch nhau); chỉ dựa vào hook (Codex không chạy). |
| Consequences | Cần quyền admin để bật ruleset. Quy tắc đổi ở một chỗ. Hook không phải sandbox, vẫn có thể bị lách. |
