# Bắt đầu làm việc với CampusHub

> **Làm việc trong 10 dòng**
>
> 1. Nhận issue được giao trên GitHub và kiểm người phụ trách cùng phụ thuộc.
> 2. Đọc AC, tài liệu liên quan và comment phạm vi/kế hoạch trước khi sửa.
> 3. Tạo nhánh từ main mới cập nhật bằng `git switch -c <tên-nhánh>`.
> 4. Commit đúng file bằng `git add <file>` rồi `git commit -m "<type>: <summary> Refs #<số-GitHub>"`.
> 5. Push nhánh bằng `git push -u origin HEAD`.
> 6. Mở PR vào main, điền template và `Closes #<số-GitHub>`, chọn Draft nếu còn việc chờ.
> 7. Xem PR → Checks, đọc log và sửa đến khi CI trên commit mới nhất xanh.
> 8. Nhờ ít nhất một thành viên khác review và xử lý nhận xét bắt buộc.
> 9. Người có quyền merge sau đủ CI/review theo kiểu Team Lead xác nhận, ví dụ merge commit dùng `gh pr merge <số-PR> --merge`.
> 10. Bàn giao trên issue, cập nhật STATUS, AI-LOG và đồng bộ Jira khi được giao.

Lệnh trong khung dùng cho issue thật được giao; thay `<...>` bằng thông tin đã kiểm, không chạy thử trên issue ví dụ.
CampusHub là web sự kiện miễn phí trong trường, MVP F01–F07, làm theo Waterfall; đọc [giới thiệu](../readme.md), [SETUP](SETUP.md) và [mục lục](README.md). Mỗi PA đã nộp là baseline; phase gate là cổng nghiệm thu trước khi sang giai đoạn tiếp theo, không thay bằng trạng thái Kanban.

## Từ vựng thường gặp

| Từ | Hiểu đơn giản |
|---|---|
| Repository, repo | Thư mục chung chứa code, tài liệu và lịch sử thay đổi |
| Git / GitHub | Git lưu lịch sử ở máy; GitHub giữ bản chung và nơi trao đổi |
| Issue | Phiếu mô tả việc cần làm, người phụ trách và tiêu chí chấp nhận |
| AC, tiêu chí chấp nhận | Điều kiện cụ thể để kiểm việc có đạt yêu cầu |
| Branch, nhánh | Dòng thay đổi riêng trước khi đưa vào bản chính |
| Commit | Một lần lưu thay đổi có lời mô tả và mã định danh |
| Push | Gửi commit từ máy lên nhánh GitHub |
| PR, pull request | Đề nghị đưa thay đổi từ nhánh riêng vào main để kiểm tra |
| Draft PR | PR nháp, chưa sẵn sàng merge |
| Review / reviewer | Người khác đọc, kiểm tra và yêu cầu sửa hoặc approve |
| Approve | Reviewer chấp nhận PR, tác giả không tự duyệt |
| Merge | Đưa thay đổi đã duyệt vào main |
| CI | GitHub tự chạy lint, kiểm kiểu, test và build |
| Jira | Công cụ giữ trạng thái, người làm và hạn cho báo cáo nhóm |
| Kanban | Bảng các cột để nhìn việc chưa làm, đang làm, đang kiểm và đã xong |
| Milestone | Nhóm đầu việc tạo thành mốc giao hàng M0–M5 |
| FR / UC / BR / NFR | Yêu cầu chức năng / tình huống sử dụng / quy tắc nghiệp vụ / yêu cầu chất lượng |
| SCR / ADR | Mã màn hình / bản ghi quyết định kiến trúc trong PA3 |

## Phân biệt các mã

| Mã | Ý nghĩa | Ví dụ có thật |
|---|---|---|
| CH-xxx | Mã đầu việc trong tiêu đề issue | CH-003 là việc Docker/PostgreSQL |
| #n | Số GitHub cấp, dùng liên kết PR với issue | [#3](https://github.com/ltnghia2422-bit/CampusHub/issues/3) chứa CH-003 |
| P0-xx | Đầu việc nền tảng Phase 0 | [P0-09, #79](https://github.com/ltnghia2422-bit/CampusHub/issues/79) là việc nhập Jira |
| SCRUM-xx | Khóa Jira cấp, không suy ra từ CH hoặc # | #3 chưa có khóa Jira được điền |
| F01–F07 | Nhóm tính năng, mỗi nhóm có nhiều issue | F01 là tài khoản và phân quyền |
| TC-xx | Mã ca kiểm thử trong PA4 đã điền | Bản PA4 chưa có trong repo, không tự đặt mã |

## Ví dụ đang mở: CH-003, issue #3

Ngày 2026-12-06, [#3](https://github.com/ltnghia2422-bit/CampusHub/issues/3) còn mở, cỡ S, chủ việc ghi Trường Sơn, không ghi phụ thuộc; truy vết PA1 môi trường. AC: Docker Compose có DB, README chạy được backend/frontend và không commit secret.
**Chỉ đọc ví dụ, không tạo nhánh, sửa file, comment hoặc đổi trạng thái #3 để minh họa.**
Nếu được giao thật, kiểm [Ready](process/definition-of-ready-done.md) và môi trường trước; Docker local chưa được kiểm đủ nên không suy ra issue đã đạt.
Nhánh minh họa là `chore/CH-003-local-postgres`; commit liên kết `Refs #3`, PR liên kết `Closes #3`, không đoán khóa Jira.

## Làm code bám PA

1. Lấy mã FR/UC từ issue và đối chiếu AC; tra UC theo tiêu đề đặc tả PA2 §7.
2. Chép nguyên văn các câu “hệ thống phải…” (system shall/must) của FR/UC/BR liên quan trong PA2 thành checklist, giữ đủ điều kiện/ngoại lệ và ghi mã yêu cầu, mục/trang nguồn cho từng dòng.
3. Ghi bảng dữ liệu, SCR và component liên quan trong PA3 cạnh từng dòng checklist để biết vị trí cài đặt theo thiết kế.
4. Mỗi dòng checklist có ít nhất một test; ghi mã TC thật của PA4 vào tên test theo [TESTING](TESTING.md), thiếu bản PA4 hoặc mã TC thì hỏi Team Lead, không tự đặt mã.
5. Thêm cột **“câu PA2 → test → kết quả”** vào bảng AC trong PR, ghi câu nguồn, tên test và kết quả chạy thật; PA không rõ thì ghi vào [DEVIATIONS](DEVIATIONS.md) hoặc hỏi Team Lead, dừng phần bị ảnh hưởng và không tự đoán.

## Chi tiết cần nhớ

1. Đọc [STATUS](STATUS.md) → issue → PA2 liên quan → PA3 → PA4 nếu có → [ARCHITECTURE](ARCHITECTURE.md) → [AGENTS](../AGENTS.md) lồng; lấy mã UC theo tiêu đề PA2 §7.
2. Comment phạm vi và kế hoạch gồm file, cách kiểm AC, rủi ro; cỡ L hoặc chạm xác thực/đồng thời/giao dịch phải chờ duyệt nếu chưa được duyệt rõ.
3. Trước tạo nhánh, chạy lần lượt `git status`, `git fetch origin`, `git switch main`, `git pull --ff-only`; giữ nguyên thay đổi người khác, không reset hoặc ghi đè khi Git báo lỗi.
4. Chọn tên nhánh theo [workflow](process/issue-workflow.md), chỉ sửa trong AC; đọc `git diff` và `git diff --cached` trước commit, không dùng `git add .` khi có việc người khác.
5. Chạy [TESTING](TESTING.md), lập bảng AC ↔ bằng chứng thật và ghi số pass/fail/skip; thiếu lệnh hoặc DB test thì nêu lý do, không đánh dấu đạt.
6. Mở PR qua Pull requests → New pull request, base main, compare nhánh của mình, dùng [template](../.github/pull_request_template.md) và điền truy vết, bằng chứng, sai khác, AI.
7. Đọc log CI trong Checks; sửa trên cùng nhánh rồi push, không tắt/xóa/nới test, báo [blocker](process/blocker-protocol.md) sau hai lần sửa có chủ đích vẫn thất bại.
8. Khi sẵn sàng, chọn Ready for review và request reviewer; approval phải từ người khác, agent tự rà không thay review của người.
9. PR #80–#82 đã dùng merge commit; kiểu merge chung chưa chốt, người merge theo xác nhận của Team Lead và [review](process/review.md), agent không merge.
10. Đăng [handoff](process/handoff.md), ghi phần còn chờ và người nhận; STATUS/AI-LOG cập nhật trong PR, phần người kiểm do người điền, Done theo [DoD](process/definition-of-ready-done.md).

## Jira, người hỗ trợ và cổng tiếp theo

GitHub giữ code/thảo luận; Jira project SCRUM tại [site nhóm](https://campushub.atlassian.net) giữ trạng thái/hạn, mỗi issue cần một Task có link chéo.
Theo [hướng dẫn nhập](../scripts/import/README.md), luồng ghi nhận là To Do → In Progress → In Review → Done; chưa kiểm trực tiếp board hoặc nhập đủ Task.
Giữ In Review khi còn thiếu DoD; người được giao đồng bộ Done sau merge và bàn giao, không đoán khóa SCRUM hoặc tạo ticket trùng.
Hỏi chủ module trong [phân công](../Task_Asignment.md) về kỹ thuật, hỏi Team Lead **Lưu Trọng Nghĩa** về quyền, reviewer, ngày hạn và quyết định chưa chốt.
Milestone M0 nền tảng, M1 danh tính, M2 khám phá/đăng ký, M3 thông báo/vòng đời, M4 chất lượng, M5 demo/PA5; một PR merge chưa tự nghiệm thu milestone hoặc G0.
Thiếu PA4 đã điền thì nhờ Phạm Nhựt Anh/Team Lead; sai khác theo [DEVIATIONS](DEVIATIONS.md) và [change request](process/change-request.md), không tự sửa PA.
Dùng AI phải theo AGENTS và ghi [AI-LOG](ai-usage/AI-LOG.md); không đưa bí mật hoặc dữ liệu cá nhân thật vào công cụ.

## Vòng đời issue

```mermaid
flowchart LR
    A["Ready, đọc PA và kế hoạch"] --> B["Duyệt nếu cần"]
    B --> C["Nhánh, code và test"]
    C --> D["PR, CI và người khác review"]
    D --> E["Người có quyền merge"]
    E --> F["Bàn giao, đồng bộ Jira"]
```
