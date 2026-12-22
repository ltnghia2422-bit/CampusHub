# CH-906 · Hiệu chỉnh báo cáo tuần W02–W10 (bằng chứng)

Issue #271. Lead phê duyệt 61 đề xuất ở mục 1 và trả lời mục 3 trong nội dung issue. Đã áp vào `docs/management/weekly/`.
Mục 1 là bản đề xuất như đã được duyệt; các chỗ khác đi khi áp nằm ở bảng ngay dưới.

## Điều chỉnh khi áp (sau khi Lead trả lời)

| Mục 1, dòng | Đề xuất ban đầu | Đã áp | Căn cứ |
|---|---|---|---|
| 1, 2, 6–9, 15, 16, 18, 19 | Số cũ kèm "source to be confirmed" | `N/A (pre-repo)` cho Commits và PR của W02–W06 | #271, điểm #1 |
| 41 | "1 (originally reported 18; source to be confirmed)" | "1 (originally reported 18)" | #271, điểm #4 |
| 58 | W10 Tasks completed 7 / tổng 36 | **8 / tổng 37** (đề xuất đếm thiếu một hàng Done: hàng cross-member review) | Đếm lại bằng script |
| 44, 61 | "to be confirmed: no defect list" | "as reported; no per-week defect list" | #271, điểm #5 |
| (mới) W09 | Plan giao Attendance/Statistics cho Ngô | Giữ kế hoạch, thêm ghi chú Phạm Nhựt Anh thực hiện | #271, điểm #7 |
| (mới) mọi tuần | — | Revision Note: cách đếm, thời điểm tổng hợp, khoảng trống lịch | #271, điểm #2, #3, #4, #6, #8 |

## Còn chờ xác nhận (#9–#12)

| # | Ai | Câu hỏi | Báo cáo đang ghi |
|---|---|---|---|
| 9 | Ngô Trung Nghĩa | Trước 19/12 có làm notifications ngoài repo không? | W09: không thấy code, "(to be confirmed)" |
| 10 | Hoàng Anh Quân | Trước 18/12 có làm frontend ngoài repo không? | W09: không có commit, "(to be confirmed)" |
| 11 | Phạm Nhựt Anh | Đến 13/12 đã có Playwright/QA harness chưa? Chia PA4 §2.1–2.5 thế nào? | W09: ghi việc đề xuất contract và viết code đăng ký |
| 12 | Nguyễn Trường Sơn | W03 Risk Register theo WBS (Sơn) hay bảng đóng góp PA1 (Quân)? | W03: ghi cả hai, "(to be confirmed)" |

Mục 3 bên dưới giữ nguyên câu hỏi gốc. Mục 4 là đề xuất cho PA5/slide, **không** thuộc phạm vi CH-906.

## 0. Cách đếm

| Chỉ số | Định nghĩa | Nguồn, thời điểm |
|---|---|---|
| Commits | Commit không tính merge, không tính Dependabot, có trên `origin/main`, gán tuần theo **author date** (UTC+7) | `git log`, `main` = `51b855d`, đo 22/12 |
| PR merged | PR của thành viên **merge vào `main`**, theo ngày merge. Dependabot ghi riêng | GitHub GraphQL, 22/12 |
| PR reviewed | Trong số trên, PR có review hoặc comment của thành viên khác. Không phải approval | Như trên |
| Tasks completed | Số hàng Done trong bảng Task Status | Bản dự thảo |

- Tính cả nhánh PR chưa vào `main`: W09 54 commit, W10 193 (bảng dùng 46 và 174).
- PR merge vào **bất kỳ nhánh nào** (cách PA5 §2.3 đang đếm) đến hết 21/12: 97 của thành viên, 20 Dependabot. PA5 ghi 89 tại `050c75c`; 8 PR merge sau đó khớp đúng phần chênh.
- PR merge vào `main` đến hết 21/12: 83 của thành viên, 20 Dependabot.
- Ngày merge không phải ngày làm xong. Ở đâu cần, dự thảo ghi cả ngày viết và ngày merge. Code chỉ nằm trên máy cá nhân, chưa push, thì repo không thấy được.
- Test tự động đạt không phải nghiệm thu. Chưa có lượt nghiệm thu hay release sign-off nào.

## 1. Bảng sai lệch và đề xuất sửa

| # | File | Vị trí | Nội dung cũ | Đề xuất | Bằng chứng |
|---|---|---|---|---|---|
| 1 | W02 | Metrics · Commits | 4 / tổng 4 | 4 (source to be confirmed) / tổng 4 (source to be confirmed) | Repo tạo 19/11 nên không kiểm được trong repo này |
| 2 | W02 | Metrics · Pull requests merged / reviewed | 1 / 1 / tổng 1 / 1 | 1 / 1 (source to be confirmed) / tổng 1 / 1 (source to be confirmed) | Như trên; PR đầu tiên của repo mở 05/12 |
| 3 | W03 | 1.1.6 Risk Register · cột 2 | Nguyễn Trường Sơn | Nguyễn Trường Sơn / Hoàng Anh Quân | PA1 §1: Part 5 Risk Management = Quân; Part 4.5–4.6 + Part 6 = Sơn; WBS PA1 giao 1.1.6 cho Sơn |
| 4 | W03 | 1.1.6 Risk Register · cột 6 | Protected main, standard /docs, /pa, /src tree | Protected main, standard /docs, /pa, /src tree. WBS assigned 1.1.6 to Nguyễn Trường Sơn; PA1 §1 credits Part 5 (Risk Management) to Hoàng Anh Quân, and Parts 4.5–4.6 and 6 to Nguyễn Trường Sơn (to be confirmed) | PA1 §1: Part 5 Risk Management = Quân; Part 4.5–4.6 + Part 6 = Sơn; WBS PA1 giao 1.1.6 cho Sơn |
| 5 | W03 | 1.1.2 Vision · cột 6 | Completed Part 2.1–2.3 in PA1 | Completed Part 2.1–2.3 in PA1. PA1 §1 credits Part 2 (Vision) to Lưu Trọng Nghĩa and Part 3 to Ngô Trung Nghĩa (to be confirmed) | PA1 §1: Part 2 (Vision) = Lưu Trọng Nghĩa; Part 3 = Ngô Trung Nghĩa |
| 6 | W03 | Metrics · Commits | 18 / tổng 22 | 18 (source to be confirmed) / tổng 22 (source to be confirmed) | Repo tạo 19/11 nên không kiểm được trong repo này |
| 7 | W03 | Metrics · Pull requests merged / reviewed | 5 / 5 / tổng 6 / 6 | 5 / 5 (source to be confirmed) / tổng 6 / 6 (source to be confirmed) | Như trên; PR đầu tiên của repo mở 05/12 |
| 8 | W04 | Metrics · Commits | 14 / tổng 36 | 14 (source to be confirmed) / tổng 36 (source to be confirmed) | Repo tạo 19/11 nên không kiểm được trong repo này |
| 9 | W04 | Metrics · Pull requests merged / reviewed | 4 / 4 / tổng 10 / 10 | 4 / 4 (source to be confirmed) / tổng 10 / 10 (source to be confirmed) | Như trên; PR đầu tiên của repo mở 05/12 |
| 10 | W05 | 1.2.6 (SCRUM-28, 30) · cột 4 | Done | In Progress | PA2 AI log: nối và kiểm prototype Figma ngày 06–07/11, sau ngày họp 31/10 |
| 11 | W05 | 1.2.6 (SCRUM-28, 30) · cột 5 | 100% | — | PA2 AI log: nối và kiểm prototype Figma ngày 06–07/11, sau ngày họp 31/10 |
| 12 | W05 | 1.2.6 (SCRUM-28, 30) · cột 6 | 12 sampled pairs >= 4.5:1; incognito verified | Prototype flows connected and checked on 6–7 November (PA2 AI Usage Log); 12 sampled pairs >= 4.5:1 | PA2 AI log: nối và kiểm prototype Figma ngày 06–07/11, sau ngày họp 31/10 |
| 13 | W05 | Biên bản · Hoàng Anh Quân | Completed SCRUM-28, 30, 18, 19 | Worked on SCRUM-28, 30 (prototype checks finished 6–7 November), 18, 19 | PA2 AI log: nối và kiểm prototype Figma ngày 06–07/11, sau ngày họp 31/10 |
| 14 | W05 | Metrics · Tasks completed | 5 / tổng 18 | 4 / tổng 17 | Đếm số hàng Done trong Task Status sau hiệu chỉnh (cách W02–W08 đang dùng) |
| 15 | W05 | Metrics · Commits | 22 / tổng 58 | 22 (source to be confirmed) / tổng 58 (source to be confirmed) | Repo tạo 19/11 nên không kiểm được trong repo này |
| 16 | W05 | Metrics · Pull requests merged / reviewed | 6 / 6 / tổng 16 / 16 | 6 / 6 (source to be confirmed) / tổng 16 / 16 (source to be confirmed) | Như trên; PR đầu tiên của repo mở 05/12 |
| 17 | W06 | Metrics · Tasks completed | 1 / tổng 19 | 1 / tổng 18 | Đếm số hàng Done trong Task Status sau hiệu chỉnh (cách W02–W08 đang dùng) |
| 18 | W06 | Metrics · Commits | 16 / tổng 74 | 16 (source to be confirmed) / tổng 74 (source to be confirmed) | Repo tạo 19/11 nên không kiểm được trong repo này |
| 19 | W06 | Metrics · Pull requests merged / reviewed | 5 / 5 / tổng 21 / 21 | 5 / 5 (source to be confirmed) / tổng 21 / 21 (source to be confirmed) | Như trên; PR đầu tiên của repo mở 05/12 |
| 20 | W07 | Metrics · Tasks completed | 5 / tổng 24 | 5 / tổng 23 | Đếm số hàng Done trong Task Status sau hiệu chỉnh (cách W02–W08 đang dùng) |
| 21 | W07 | Metrics · Commits | 20 / tổng 94 | 2 in this repository (originally reported 20) / tổng 2 | git log origin/main --no-merges theo author date (UTC+7), bỏ Dependabot; đo 22/12 tại 51b855d |
| 22 | W07 | Metrics · Pull requests merged / reviewed | 7 / 7 / tổng 28 / 28 | 0 / 0 in this repository (originally reported 7 / 7) / tổng 0 / 0 | GitHub: PR của thành viên merge vào main; 'reviewed' = có review/comment của người khác |
| 23 | W08 | Metrics · Tasks completed | 5 / tổng 29 | 5 / tổng 28 | Đếm số hàng Done trong Task Status sau hiệu chỉnh (cách W02–W08 đang dùng) |
| 24 | W08 | Metrics · Commits | 24 / tổng 118 | 0 in this repository (originally reported 24) / tổng 2 | git log origin/main --no-merges theo author date (UTC+7), bỏ Dependabot; đo 22/12 tại 51b855d |
| 25 | W08 | Metrics · Pull requests merged / reviewed | 8 / 8 / tổng 36 / 36 | 0 / 0 in this repository (originally reported 8 / 8) / tổng 0 / 0 | GitHub: PR của thành viên merge vào main; 'reviewed' = có review/comment của người khác |
| 26 | W09 | 1.5.0 Phase 0 · cột 6 | FastAPI skeleton, PostgreSQL 15 Docker, Ruff/Mypy/Pytest CI, 16 core tables | FastAPI and React/Vite/Vitest skeletons, PostgreSQL 15 Docker, CI, migration 0001 (05/12, #80); migrations 0002–0003 written and merged 13/12 (#104); 16 core tables | #80 (05/12), #104 (viết và merge 13/12) |
| 27 | W09 | 1.5.1 F01 Auth · cột 4 | Done | In Progress | #105 (13/12); #141 (16/12); #145–#151 (18/12) |
| 28 | W09 | 1.5.1 F01 Auth · cột 5 | 100% | — | #105 (13/12); #141 (16/12); #145–#151 (18/12) |
| 29 | W09 | 1.5.1 F01 Auth · cột 6 | `/api/auth/*`, `/api/admin/accounts/*`, bcrypt & HS256 JWT (<=60m) | By 13/12: password hashing and JWT primitives merged (#105). IdentityService (#141) and auth/admin endpoints (#145–#151) were written and merged 16–18/12 | #105 (13/12); #141 (16/12); #145–#151 (18/12) |
| 30 | W09 | 1.5.3 F04–F05 · cột 2 | Ngô Trung Nghĩa / Nguyễn Trường Sơn | Phạm Nhựt Anh | Task_Asignment §1, §2.3: F04/F05 của Phạm; commit đăng ký 12–13/12 đều của Phạm |
| 31 | W09 | 1.5.3 F04–F05 · cột 5 | 80% | — | Task_Asignment §1, §2.3: F04/F05 của Phạm; commit đăng ký 12–13/12 đều của Phạm |
| 32 | W09 | 1.5.3 F04–F05 · cột 6 | Core transactional registration & priority release task implemented | Contracts proposed 12/12; registration, cancellation, history, roster and release code written 13/12 on feature branches, merged later | Task_Asignment §1, §2.3: F04/F05 của Phạm; commit đăng ký 12–13/12 đều của Phạm |
| 33 | W09 | 1.5.4 F06 · cột 5 | 75% | — | Không có commit notifications nào trước 19/12 trên nhánh đã push; #99 do Phạm mở 12/12 |
| 34 | W09 | 1.5.4 F06 · cột 6 | Transactional `NotificationService.record_outcome` integrated with DB tx | Transaction contract raised in #99 (12/12). No notification code on any pushed branch by 13/12; implementation commits are dated 19/12 (#158, #159) (to be confirmed) | Không có commit notifications nào trước 19/12 trên nhánh đã push; #99 do Phạm mở 12/12 |
| 35 | W09 | 1.5.5 Frontend · cột 5 | 65% | — | 0484075 (Sơn, 05/12); commit đầu của Quân 18/12; qa/ từ 20/12 |
| 36 | W09 | 1.5.5 Frontend · cột 6 | React 18 + Vite + Tailwind setup; SCR-01, SCR-02, SCR-04 in progress | React/Vite/Tailwind/Vitest skeleton by Nguyễn Trường Sơn (05/12, #80). No SCR screen on any pushed branch by 13/12 (to be confirmed) | 0484075 (Sơn, 05/12); commit đầu của Quân 18/12; qa/ từ 20/12 |
| 37 | W09 | Biên bản · Ngô Trung Nghĩa | Implemented Notifications service & F04/F05 integration hooks | Commented on PR #104; notification implementation not found in the repository for this period (to be confirmed) | PR #104 có comment của Ngô; không có code notifications |
| 38 | W09 | Biên bản · Nguyễn Trường Sơn | Completed Phase 0, CI/CD, Migrations 0001–0003, F01 Auth & F07 Admin accounts | Completed Phase 0 (backend and React skeletons), CI/CD, Migrations 0001–0003, password hashing and JWT primitives | #80, #104, #105; F01 và F07 account chưa merge đến 13/12 |
| 39 | W09 | Biên bản · Hoàng Anh Quân | Bootstrapped React + Vite + Tailwind, AuthContext, Login/Register UI | No commit in the repository before 18/12 (to be confirmed) | git log: commit đầu 18/12 |
| 40 | W09 | Biên bản · Phạm Nhựt Anh | Set up Vitest & Playwright QA harness, reviewed PRs & traceability | Proposed F04/F05 contracts (#99, #101) and wrote registration code (12–13/12) | #99, #101 (12/12); commit a0da143, 647fde8 |
| 41 | W09 | Metrics · Tasks completed | 18 / tổng 62 | 1 (originally reported 18; source to be confirmed) / tổng 29 | Đếm số hàng Done trong Task Status sau hiệu chỉnh (cách W02–W08 đang dùng) |
| 42 | W09 | Metrics · Commits | 74 / tổng 168 | 46 on main, non-merge (originally reported 74) / tổng 48 | git log origin/main --no-merges theo author date (UTC+7), bỏ Dependabot; đo 22/12 tại 51b855d |
| 43 | W09 | Metrics · Pull requests merged / reviewed | 28 / tổng 54 | 5 / 1, plus 10 Dependabot (originally reported 28 / 54) / tổng 5 / 1 | GitHub: PR của thành viên merge vào main; 'reviewed' = có review/comment của người khác |
| 44 | W09 | Metrics · Open defects (PA5) | 4 / tổng 4 | 4 (to be confirmed: no defect list) / tổng 4 (to be confirmed) | Không có danh sách mã lỗi |
| 45 | W10 | 1.5.6 Extensions · cột 6 | All optional extensions isolated from core MVP F01–F07 | F01-EXT (#209) and F09-A (#183, #208) by Nguyễn Trường Sơn; F06-EXT (#193) by Ngô Trung Nghĩa; merged 20/12. Optional extensions isolated from core MVP F01–F07 | #183, #208, #209 (Sơn); #193 (Ngô); đều merge 20/12 |
| 46 | W10 | 1.5.7 Full Frontend · cột 6 | 117/117 Vitest tests passing; responsive 360/768/1366 verified | 10/14 screens at 050c75c (21/12 17:45); SCR-10–12 and SCR-14 reached main by 21/12 20:34 (#244, #253); the UC-03 request page merged 22/12 (#261). Phạm Nhựt Anh wrote SCR-03, 06–12; Hoàng Anh Quân wrote SCR-01, 02, 05, 13, 14 and shared SCR-04. 117 Vitest passed at 050c75c; CH-803 covers 360 and 1366 (768 to be confirmed) | 050c75c: 10/14; #244, #253 (21/12); #261 (22/12); git blame |
| 47 | W10 | 1.6.1 System Testing · cột 4 | Done | In Progress | PA5 nháp §2–3: chưa có release sign-off; k6 chạy trên máy dev |
| 48 | W10 | 1.6.1 System Testing · cột 5 | 100% | — | PA5 nháp §2–3: chưa có release sign-off; k6 chạy trên máy dev |
| 49 | W10 | 1.6.1 System Testing · cột 6 | Zero open Critical/High defects; CodeQL 0 alerts; `npm audit` 0 | Automated tests passed: 1,007 pytest (2 skipped, 05e6afe), 117 Vitest (050c75c), CH-803 CI 28/28 (050c75c), 42/42 local on an earlier commit; 94% coverage (2644085); CodeQL and npm audit clean; k6 run on a developer machine, not profile P01. Acceptance not performed, no release sign-off; open Critical/High count not verified | PA5 nháp §2–3: chưa có release sign-off; k6 chạy trên máy dev |
| 50 | W10 | Task Status · hàng mới | (không có) | 1.5.1 F01 Auth & account administration (#141, #145–#151), CH-010 seed data (#148), CH-604 release-tick workflow (#156, #207) · Nguyễn Trường Sơn · — · Done · 100% · Merged 16–20/12; the CH-604 schedule stays disabled until deployment secrets exist | PR merge trong 14–21/12 nhưng báo cáo gốc không có hàng |
| 51 | W10 | Task Status · hàng mới | (không có) | 1.5.3 F04–F05 Registrations, F08 Statistics & Attendance · Phạm Nhựt Anh · — · Done · 100% · Registration routes, release task and attendance/statistics (#128–#130, #144, #154); written from 13/12, merged from 15/12 | PR merge trong 14–21/12 nhưng báo cáo gốc không có hàng |
| 52 | W10 | Task Status · hàng mới | (không có) | 1.5.4 F06 Notifications & Follow, F07 Admin reviews · Ngô Trung Nghĩa · — · Done · 100% · #158, #159, #170; written and merged 19/12 | PR merge trong 14–21/12 nhưng báo cáo gốc không có hàng |
| 53 | W10 | Task Status · hàng mới | (không có) | 1.6.2 Cross-member pull request review (comments, not formal approvals) · All Members · — · Done · — · PRs with a review or comment by a non-author, 14–21/12: Nguyễn Trường Sơn 15, Phạm Nhựt Anh 9, Ngô Trung Nghĩa 4, Lưu Trọng Nghĩa 2 (approvals), Hoàng Anh Quân 1 | GitHub reviews và comments trên PR |
| 54 | W10 | Biên bản · Ngô Trung Nghĩa | Finished F06-EXT email notifications, Attendance/Stats, and 19-slide `CampusHub-PA1-PA5-Showcase.pptx` | Finished F06/F07, F06-EXT email notifications and the `CampusHub-PA1-PA5-Showcase.pptx` deck (19 slides) | Attendance/Stats là của Phạm (#128, #129) |
| 55 | W10 | Biên bản · Phạm Nhựt Anh | Completed SCR-03..12 UI polish, Vite proxy fix (#218), Playwright 42/42 E2E (CH-803), k6 P95 pool fix (CH-804) | Finished F04/F05, F08 attendance/statistics, SCR-03 and SCR-06–12, UI polish, Vite proxy fix, Playwright 42/42 E2E (CH-803), k6 P95 pool fix (CH-804) | git blame, #128, #129, #249–#251 |
| 56 | W10 | Biên bản · Nguyễn Trường Sơn | Finished F01-EXT Lockout, F09a To-Do, CH-802 RBAC matrix, CH-807 OWASP/CORS, PA4/PA5 reports | Finished F01, CH-010 seed, CH-604 workflow, F01-EXT Lockout, F09a To-Do, CH-802 RBAC matrix, CH-807 OWASP/CORS, PA4/PA5 report parts and peer reviews | #145–#151, #156, #206, #209, #212 |
| 57 | W10 | Biên bản · Hoàng Anh Quân | Completed UI styling, role-based navigation, and frontend components | Completed SCR-01, 02, 05, 13, 14, SCR-04 actions, follow and notice forms, role-based navigation | git blame; #190, #244 |
| 58 | W10 | Metrics · Tasks completed | 34 / tổng 96 | 7 (originally reported 34; source to be confirmed) / tổng 36 | Đếm số hàng Done trong Task Status sau hiệu chỉnh (cách W02–W08 đang dùng) |
| 59 | W10 | Metrics · Commits | 112 / tổng 280 | 174 on main, non-merge (originally reported 112) / tổng 222 | git log origin/main --no-merges theo author date (UTC+7), bỏ Dependabot; đo 22/12 tại 51b855d |
| 60 | W10 | Metrics · Pull requests merged / reviewed | 46 / tổng 100 | 78 / 21, plus 10 Dependabot (originally reported 46 / 100) / tổng 83 / 22 | GitHub: PR của thành viên merge vào main; 'reviewed' = có review/comment của người khác |
| 61 | W10 | Metrics · Open defects (PA5) | 0 / tổng 0 | 0 (to be confirmed: no defect list) / tổng 0 (to be confirmed) | Không có danh sách mã lỗi |

## 2. Bản dự thảo

`W02-status.md` … `W10-status.md` trong thư mục này.

## 3. Cần Lead hoặc thành viên xác nhận

| # | Ai | Câu hỏi |
|---|---|---|
| 1 | Lead | Số commit/PR của W02–W08 lấy từ đâu (Jira, Google Docs, repo khác)? Repo này tạo 19/11 nên không kiểm được W02–W06; W07/W08 repo có 2 và 0 commit |
| 2 | Lead | Báo cáo tuần được viết lúc nào? Git chỉ cho biết ngày commit 21/12. Q5 §5.2 nói bản nháp từng nằm trong thư mục template, nhưng Git không có bản đó |
| 3 | Lead | Biên bản họp (điểm danh, "Done since last meeting") có bản gốc không? W10 họp 19/12 nhưng nội dung gồm việc đến 21/12 |
| 4 | Lead | "Tasks completed" 18 (W09) và 34 (W10) đếm theo gì? |
| 5 | Lead | Open defects 4 (W09) và 0 (W10): danh sách mã lỗi nào? |
| 6 | Lead | Chọn cách đếm PR: chỉ vào `main` (dự thảo) hay mọi nhánh (PA5 §2.3)? |
| 7 | Lead | W08 kế hoạch không có hàng F04/F05; W09 kế hoạch giao Attendance/Statistics cho Ngô Trung Nghĩa, thực tế Anh Phạm làm. Có đổi phân công không? |
| 8 | Lead | Không có báo cáo cho 02–08/11 và 30/11–04/12; số tuần lệch lịch PA1. Mã rủi ro R7, R-01, R-02 bị dùng cho nhiều rủi ro khác nhau |
| 9 | Ngô Trung Nghĩa | Trước 19/12 có làm notifications ngoài repo không (W09)? |
| 10 | Quân | Trước 18/12 có làm frontend ngoài repo không (W09)? |
| 11 | Anh Phạm | Đến 13/12 đã có Playwright/QA harness chưa? PA4 §2.1–2.5 chia với Sơn (§2.2, §2.5) và Quân (§2.3) thế nào? |
| 12 | Sơn | W03 Risk Register: theo WBS (Sơn) hay theo bảng đóng góp PA1 (Quân)? |
| 13 | Mọi người | Phần trăm tiến độ (85%, 80%, 75%, 65%) không đo được. Dự thảo để "—" ở hàng đổi trạng thái; riêng 85% của Lead giữ nguyên như số tự khai |
| 14 | Lead | Cột "% done" và "Overall status" là đánh giá của Lead, dự thảo không đổi màu trạng thái |

Jira (`SCRUM-xx`), `CampusHub_Tasks.docx` và biên bản gốc chưa đọc được.

## 4. PA5 và slide cần đồng bộ

| # | Ở đâu | Đang ghi | Cần sửa | Bằng chứng |
|---|---|---|---|---|
| 1 | **Slide 3** (bản trên `main`) | Quân làm "Frontend SPA (10/14: SCR-01..09, 13)"; phần Phạm không có UI | SCR-03, 06–09 tại `050c75c` là của **Anh Phạm** (sau đó thêm SCR-10–12) | `git blame` tại `050c75c` |
| 2 | Slide 1, 2, 5, 14; PA5 §2.2 | 18/23 UC, 10/14 màn hình | Đúng tại `050c75c`. Hoặc giữ kèm mốc, hoặc cập nhật 23/23, 14/14 (từ `19d56bb`, 22/12) | #244, #253, #261, #262 |
| 3 | Slide 1, 2; PA5 §2.4, §3 | 1,007+ pytest, 117 Vitest | Luôn kèm commit: 1.007 passed (`05e6afe`), 117 Vitest (`050c75c`), 1.013/142 (`19d56bb`), 1.024/153 (`51b855d`) | CI, chạy lại 22/12 |
| 4 | Slide 3; PA5 §2.3 | 89 PR thành viên, 20 Dependabot | Ghi rõ "mọi nhánh, tại `050c75c`" | mục 0 |
| 5 | Q5 §5.1 | ~280 commit, ~100 PR | Theo định nghĩa mục 0: 222 commit, 83 PR vào `main` (97 mọi nhánh) đến 21/12 | mục 0 |
| 6 | Q5 §5.1 | "94% branch coverage"; công sức "~Balanced" | 94% là coverage tổng có đo nhánh, tại `2644085`; không có số giờ thực tế | PA5 nháp D.3 |
| 7 | Q5 §5.1 | 100% MVP, 14 màn hình | Ghi mốc (sau `050c75c`) và "chưa nghiệm thu" | như #2 |
| 8 | PA5 §1 (bản `.docx` ở máy) | `<Student1>…<Student5>` | Điền bảng đóng góp | bản 21/12, cần kiểm bản mới hơn |
| 9 | `pa5-implementation-draft.md` (README đang link) | Trạng thái tại `bd07202` | Ghi là bản cũ hoặc thay bằng bản cuối | file |

Cập nhật theo slide ở PR #252 (`62dad1a`, đang mở và đang xung đột với `main`): slide 5 **đã sửa** phần ghi công màn hình (Phạm: SCR-06–12; Quân: SCR-01/02/04/05/13/14), nên mục 1 ở bảng trên chỉ còn đúng với bản trên `main`. Số giờ 78h/74h/73,5h/73h/71,5h trên slide đó lấy từ PA1 §4.3.3, là giờ **kế hoạch**; nên ghi rõ "planned" để không bị đọc là giờ thực tế. Các slide khác của #252 chưa đối chiếu lại.
