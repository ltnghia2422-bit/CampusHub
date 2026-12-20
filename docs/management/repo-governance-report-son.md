# Báo cáo Repository Governance (PA1 WBS 1.6.2) của Sơn

Ngày 20/12/2026, `main` `2644085`. Người lập: Nguyễn Trường Sơn (24127233), có hỗ trợ Claude Code (AI-071). Nguồn chuẩn: PA1 WBS 1.6.2 ("Enforce branch protection on main, mandatory peer PR approvals, Conventional Commits formatting, and zero committed secrets/.env files") và PA1 §6.3 (main được bảo vệ, ít nhất một approval của thành viên khác; Conventional Commits; không commit secret; README và `.gitignore`; giảng viên và TA có quyền truy cập).
Dữ liệu lấy từ GitHub API bằng tài khoản `TruongSn` (quyền write, **không** admin). Không thay đổi cấu hình repository nào. Sơn không viết lại lịch sử review hay commit.

## 1. Tóm tắt
| Yêu cầu PA1 | Kết quả đo thật | Trạng thái |
|---|---|---|
| Bảo vệ `main` | `GET /branches/main`: `protected=false`, `required_status_checks.enforcement_level=off`; `rulesets=[]`; `rules/branches/main=[]` | **Chưa đạt** (cần Lead, quyền admin) |
| Mỗi PR có approval của người khác | Trong 68 PR đã merge không tính Dependabot: 3 PR có approval chính thức (#158, #183, #199) | **Chưa đạt** |
| Conventional Commits | 177/191 commit không merge đúng quy ước; 14 commit không đúng, đều của tài khoản `24172643` | Gần đạt (xem 4) |
| Không commit secret/.env | `.env` bị `.gitignore`; chỉ `.env.example` được theo dõi; quét lịch sử không thấy khớp (heuristic) | Đạt theo bằng chứng có được; secret scanning không xác minh được |

## 2. Peer review (6.1)
Tổng PR: 95 (88 merged, 5 closed không merge, 2 open lúc đo). Merged theo tác giả: Nhựt Anh `AnhPham2710apg` 34, Sơn 23, Dependabot 20, Trung Nghĩa `ntnghia1612` 6, Quân `haquan2434-droid` 4, Lead `ltnghia2422-bit` 1. Người merge: Lead 85, Sơn 3.

Trong 68 PR đã merge không phải Dependabot:
| Loại bằng chứng | Số PR | PR |
|---|---|---|
| **Approval chính thức** (review APPROVED của người khác) | 3 | #158 (Sơn duyệt PR của Trung Nghĩa), #183 và #199 (Lead duyệt PR của Sơn) |
| Review kỹ thuật dạng COMMENTED, không approval | 11 | #141, #159, #170, #173, #176, #184, #186, #187, #189, #190, #193 |
| Chỉ có comment người khác trên PR | 7 | #80, #104, #130, #133, #152, #156, #206 |
| Không có review hoặc comment người khác | 47 | còn lại |
20 PR Dependabot đều do Lead merge, không có review người (cập nhật phụ thuộc theo `dependabot.yml`, CI xanh theo kiểm tra từng PR không được rà lại ở đây).

Thành thật cần ghi: **ba PR đầu của Sơn (#80 Phase 0, #81 CH-006, #82 CH-007a) do chính Sơn merge**, không có approval của người khác (xem 6.5). Phần lớn PR đã merge không có approval chính thức; review của nhóm chủ yếu là comment kỹ thuật. Nhiều PR vào nhánh tích hợp (`back-end-events`, `feat/CH-60x`) chứ không vào `main`.

**PR do Sơn review hoặc comment kỹ thuật (12):** review chính thức trên GitHub ở 9 PR đã merge (#158 APPROVED; #173, #176, #184, #186, #187, #189, #190, #193 dạng COMMENTED) và comment trên #130, #133, #152. Chỉ #158 là approval; phần còn lại là review/comment kỹ thuật ("nhận xét, không phải approve"). Chi tiết vấn đề nêu và cách xử lý nằm trong AI-LOG (`AI-REVIEW-*`, `AI-MUTATION-20-12`) và các comment trên PR; ví dụ mutation testing #173/#176 và đính chính số liệu #186. Sơn không tự approve PR của mình và không tạo approval giả.

## 3. Branch protection (6.2)
Kết quả đo: `main` chưa được bảo vệ (xem bảng 1). Tài khoản Sơn thiếu quyền admin nên `branches/main/protection` trả 404, không đọc được cấu hình đầy đủ; các trường `protected`, `rulesets`, `rules/branches` đọc được và đều cho thấy không có bảo vệ. #5 (CH-005) đã đóng `NOT_PLANNED` ngày 08/12 với comment của Sơn ngày 05/12: "Chờ Team Lead (cần quyền admin): ruleset cho main, secret scanning/push protection, Dependabot alerts". Cổng G0 (#78) đã ghi "main được bảo vệ: Không đạt". **Chưa có bằng chứng Lead đã bật bảo vệ sau đó.** CI vẫn chạy trên PR nhưng không bắt buộc; mọi merge vào `main` không bị chặn về mặt kỹ thuật. Cần Lead xác nhận hoặc bật (Sơn không đổi cấu hình).

## 4. Conventional Commits (6.3)
Quy ước ở PA1 §6.3 và `docs/process/issue-workflow.md`. Trong 191 commit không phải merge trên `main`: 177 đúng dạng `type(scope): mô tả`, **14 không đúng**, tất cả của `24172643` (tài khoản dùng chung trước khi quy trình ổn định, ví dụ `add more docs`, `Db update, fix issue`, `first commit`). 144 commit merge dạng `Merge pull request`/`Merge branch`. Không rewrite lịch sử hay force-push. Đề xuất: giữ nguyên, ghi nhận như sai lệch lịch sử; áp dụng kiểm tra tiêu đề commit trong CI nếu Lead muốn (ngoài phạm vi, không tự thêm).
Phát hiện phụ: `docs/process/issue-workflow.md` yêu cầu `Refs #<issue>` ở cuối commit; không đo mức tuân thủ.

## 5. Quản lý secret (6.4)
- `.gitignore` chặn `.env` và `.env.*`, trừ `.env.example`; `git ls-files` chỉ có `.env.example` (placeholder `change-me`, cố ý ngắn hơn 32 ký tự).
- Lịch sử Git: không có tệp `.env`/`.pem`/`.key` nào từng được thêm (ngoài `.env.example`); không khớp mẫu khóa riêng, `ghp_…`, `AKIA…`, URL PostgreSQL có mật khẩu tới host cloud. Đây là quét theo mẫu, **không** phải công cụ chuyên dụng như gitleaks.
- CodeQL: workflow `codeql.yml` chạy (python, javascript-typescript, actions), kiểm CH-807: 0 alert mở. `dependabot.yml` bật cập nhật pip, npm, github-actions hằng tuần; Dependabot **alerts bị tắt** (API trả 403 "disabled") và secret scanning không đọc được (404, nhiều khả năng do thiếu quyền hoặc chưa bật): cần Lead bật. CI chạy `pip-audit` và `npm audit` ở chế độ chỉ cảnh báo.
- Không có giá trị secret nào được in trong báo cáo này.

## 6. Cổng G0 và công việc lịch sử (6.5)
| Issue | Đóng | Việc | Xử lý thực tế |
|---|---|---|---|
| #3 CH-003 | NOT_PLANNED 08/12 | docker-compose, `.env.example`, README | Đã có trong PR #80 (`docker-compose.yml`, `.env.example`, `readme.md`); tiêu chí `compose up` lúc đó "Chưa đạt"; hôm nay: DB chạy bằng compose, README đúng cho DB/migration/seed/backend, **frontend không gọi được `/api` (#218)** |
| #5 CH-005 | NOT_PLANNED | bảo vệ `main`, template, AI-LOG, weekly | Template, AI-LOG, `docs/management/weekly/` (chỉ có `README.md`) có trong #80; **bảo vệ `main` chưa làm** (cần admin) |
| #72 P0-02 | NOT_PLANNED | AGENTS.md, CLAUDE.md, AGENTS lồng | Đã có trong repo (AGENTS.md, CLAUDE.md, `back-end/AGENTS.md`, `front-end/AGENTS.md`) |
| #78 P0-08 | NOT_PLANNED | chạy thử quy trình, nghiệm thu G0 | Sơn ghi bảng G0: 2 tiêu chí "Không đạt" (bảo vệ `main`; compose trên máy sạch có người thứ hai thử). Chưa có phê duyệt G0 chính thức trong issue |
| #79 P0-09 | NOT_PLANNED | nhập Jira CSV, gắn khóa Jira | **Chưa đủ bằng chứng.** Không có comment; Sơn không kiểm Jira và không tạo task hàng loạt |
Các issue trên bị đóng `NOT_PLANNED` thay vì `COMPLETED`; trạng thái đóng không chứng minh việc đã làm.
Cũng cần ghi: **ba PR đầu (#80, #81, #82) do Sơn tự merge** ở giai đoạn Phase 0, không có approval người khác; chưa rõ có ủy quyền bằng văn bản của Lead hay không.

## 7. Các phát hiện khác theo PA1
- Reports `W02…W10-status.docx` trong `docs/management/weekly/`: chỉ thấy `README.md` (trách nhiệm WBS 1.6.1 của Lead, không phải của Sơn).
- Giảng viên và TA có quyền truy cập repo (PA1 §6.3): danh sách collaborator chỉ có 5 thành viên (Lead admin, 4 write); không thấy giảng viên/TA. Có thể được cấp theo cách khác; **không xác minh được**.
- README, `.gitignore`, `CODEOWNERS` (Sơn: `core/`, `models/`, `auth/`; Lead các phần còn lại), PR template, issue templates: có. `CODEOWNERS` chưa có tên Nhựt Anh, Trung Nghĩa, Quân dù đã là collaborator.
- CI trên `main`: 28 lần chạy gần nhất của workflow `ci.yml` (nhánh `main`): 17 success, 11 cancelled, 0 failure.

## 8. Việc đã xong, việc cần Lead
Đã xong (Sơn): đo, audit và lập báo cáo này; không đổi cấu hình.
Cần Lead: (1) bật bảo vệ `main` (PR bắt buộc, ít nhất 1 approval, required checks `backend`, `frontend`, `checks`) hoặc ghi quyết định khác; (2) xác nhận ủy quyền self-merge #80–#82; (3) bật Dependabot alerts và secret scanning/push protection; (4) xác nhận quyền truy cập của giảng viên/TA; (5) quyết định có yêu cầu approval chính thức hồi tố hay chấp nhận review dạng comment; (6) cập nhật `CODEOWNERS`; (7) #79 Jira.
Rủi ro còn lại: merge không qua approval; không có chặn kỹ thuật với push thẳng `main` (hook của agent chỉ ràng buộc công cụ AI, không ràng buộc người).
