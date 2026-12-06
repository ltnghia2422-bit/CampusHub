# Bắt đầu làm việc với CampusHub

Đọc [giới thiệu](../readme.md), cài máy theo [SETUP](SETUP.md), rồi làm theo hướng dẫn này. Bạn không cần biết GitHub trước. Mở [mục lục](README.md) khi cần tìm tài liệu.

## 1. Dự án và cách nhóm tổ chức

CampusHub giúp xem và đăng ký sự kiện miễn phí trong trường. Người tổ chức tạo sự kiện; quản trị viên duyệt. MVP gồm F01 tài khoản, F02 khám phá, F03 quản lý sự kiện, F04 đăng ký, F05 danh sách tham gia, F06 thông báo và F07 duyệt sự kiện.

Nhóm dùng **Waterfall**: hoàn tất yêu cầu, thiết kế, kế hoạch test rồi mới cài đặt và kiểm thử. **Phase gate** là cổng nghiệm thu của một giai đoạn. Một PA (Project Assignment, bài nộp dự án) đã nộp trở thành **baseline**, tức bản chuẩn không tự ý sửa. Kanban giúp nhìn việc đang làm, không thay Waterfall bằng Scrum.

| PA | Nội dung | Khi làm việc cần dùng |
|---|---|---|
| PA1 | Kế hoạch, vai trò, cổng nghiệm thu | Quyền hạn và cách phối hợp |
| PA2 | Yêu cầu, use case và quy tắc nghiệp vụ | Hành vi hệ thống phải đáp ứng |
| PA3 | Kiến trúc, dữ liệu, màn hình | Thiết kế để cài đặt |
| PA4 | Kế hoạch và ca kiểm thử | Kết quả mong đợi để kiểm code |
| PA5 | Báo cáo cài đặt, test, demo, AI | Tổng hợp bằng chứng cuối kỳ |

PA1–PA3 có PDF trong repo. PA4 đã viết được nhắc trong kế hoạch nhưng chưa có bản để kiểm. PA5 hiện chỉ tìm được mẫu ngoài repo. Không dùng mẫu trống thay bản nhóm đã nộp. Đọc [Khác với slide/PA](DEVIATIONS.md) trước khi diễn giải điểm chưa thống nhất.

## 2. Từ vựng thường gặp

| Từ | Hiểu đơn giản |
|---|---|
| Repository, repo | Thư mục chung chứa code, tài liệu và lịch sử thay đổi |
| Git / GitHub | Git lưu lịch sử ở máy; GitHub giữ bản chung và nơi trao đổi |
| Issue | Phiếu mô tả một việc cần làm, ai làm và điều kiện chấp nhận |
| AC, tiêu chí chấp nhận | Điều kiện cụ thể để kiểm việc có đạt yêu cầu |
| Branch, nhánh | Dòng thay đổi riêng để làm việc trước khi đưa vào bản chính |
| Commit | Một lần lưu thay đổi có lời mô tả và mã định danh |
| Push | Gửi commit từ máy lên nhánh trên GitHub |
| PR, pull request | Đề nghị đưa thay đổi từ nhánh riêng vào main, nơi xem và bàn về chênh lệch |
| Draft PR | PR nháp để xem sớm; chưa sẵn sàng merge |
| Review / reviewer | Người khác đọc, kiểm tra và yêu cầu sửa hoặc approve |
| Approve | Reviewer xác nhận chấp nhận PR; tác giả không tự duyệt |
| Merge | Đưa thay đổi đã duyệt vào main |
| CI | Máy GitHub tự chạy lint, kiểm kiểu, test và build khi có PR |
| Jira | Công cụ giữ trạng thái, người làm và hạn cho báo cáo nhóm |
| Kanban | Bảng các cột để nhìn việc chưa làm, đang làm, đang kiểm và đã xong |
| Milestone | Nhóm đầu việc tạo thành mốc giao hàng M0–M5 |
| FR / UC / BR / NFR | Yêu cầu chức năng / tình huống sử dụng / quy tắc nghiệp vụ / yêu cầu chất lượng |
| SCR / ADR | Mã màn hình / bản ghi quyết định kiến trúc trong PA3 |

**Các mã không thay thế nhau:**

| Mã | Ý nghĩa | Ví dụ có thật |
|---|---|---|
| CH-xxx | Mã đầu việc trong backlog, nằm ở tiêu đề issue | CH-003 là việc Docker/PostgreSQL |
| #n | Số do GitHub cấp, dùng khi liên kết PR với issue | [#3](https://github.com/ltnghia2422-bit/CampusHub/issues/3) chứa CH-003 |
| P0-xx | Đầu việc bổ sung cho nền tảng Phase 0 | [P0-04, #74](https://github.com/ltnghia2422-bit/CampusHub/issues/74) là template issue/PR |
| SCRUM-xx | Khóa Jira do Jira cấp; không suy ra từ số CH hoặc # | Khóa của #74 chưa được điền, không đoán |
| F01–F07 | Nhóm tính năng sản phẩm, mỗi nhóm có nhiều issue | F01 là tài khoản và phân quyền |
| TC-xx | Mã ca kiểm thử trong bản PA4 đã điền | Chưa xác minh mã cụ thể trong phiên này; không tự đặt |

Đọc mã UC theo **tiêu đề đặc tả PA2 §7**. Một số readme module cũ dùng mã khác. Bảng [traceability](traceability.md) mới cho biết FR đã có đầu việc, chưa chứng minh FR đã chạy đúng.

## 3. Ai làm gì, hỏi ai

[Task_Asignment.md](../Task_Asignment.md) ghi Nguyễn Trường Sơn phụ trách core/models/auth; Lưu Trọng Nghĩa phụ trách events và quản lý nhóm; Phạm Nhựt Anh phụ trách registrations; Ngô Trung Nghĩa phụ trách notifications và phối hợp duyệt; Hoàng Anh Quân phụ trách frontend.

Hỏi chủ module về kỹ thuật. Hỏi **Team Lead Lưu Trọng Nghĩa** về quyền GitHub/Jira, phân công, reviewer, ngày hạn và quyết định chưa thống nhất. Reviewer phải là người khác tác giả. CODEOWNERS gợi ý người theo thư mục, không tự chứng minh đã review. Thiếu quyền gán người, nhãn hoặc request review thì nhờ Team Lead thao tác.

## 4. Vòng đời một issue

```mermaid
flowchart TD
    A["Chọn issue, kiểm phụ thuộc và Ready"] --> B["Đọc PA, comment phạm vi và kế hoạch"]
    B --> C{"Cần duyệt kế hoạch?"}
    C -->|Có| D["Chờ người duyệt"]
    C -->|Không| E["Tạo nhánh từ main"]
    D --> E
    E --> F["Sửa đúng phạm vi, viết test"]
    F --> G["Tự kiểm AC và lệnh"]
    G --> H["Mở PR, CI và người khác review"]
    H -->|Cần sửa| F
    H -->|Đủ điều kiện| I["Người có quyền merge"]
    I --> J["Bàn giao, STATUS, AI-LOG, đồng bộ Jira"]
```

Nếu sơ đồ không hiện: Ready → phạm vi/kế hoạch → duyệt nếu cần → nhánh → sửa/test → tự kiểm → PR/CI/review → merge → bàn giao. Thiếu bằng chứng thì giữ trạng thái đang làm/đang review.

**Ví dụ xuyên suốt:** [#74, P0-04](https://github.com/ltnghia2422-bit/CampusHub/issues/74), cỡ S, chủ việc ghi Trường Sơn, phụ thuộc P0-03 [#73](https://github.com/ltnghia2422-bit/CampusHub/issues/73). AC yêu cầu template có truy vết, bằng chứng, AI, OWASP và CODEOWNERS theo phân công. Issue đã đóng trong [PR #80](https://github.com/ltnghia2422-bit/CampusHub/pull/80), một PR gộp Phase 0. Đây là ngoại lệ lịch sử. PR #80 thiếu peer review của người khác, xem DEVIATIONS; không dùng nó làm mẫu đạt đầy đủ DoD.

**Chỉ đọc ví dụ. Không mở lại issue, tạo nhánh, đăng comment, commit hoặc đổi Jira của #74 để luyện tập.** Các bước dưới áp dụng cho issue mới bạn được giao. Đọc các thao tác mẫu như một lượt diễn tập.

## 5. Làm một issue, từng bước

1. **Nhận việc và kiểm điều kiện.** Trên GitHub mở repo → Issues → issue được giao. Đọc AC, người phụ trách, nhãn, milestone và mục Phụ thuộc. Mở từng issue phụ thuộc, kiểm nó đã đóng và có bằng chứng. Với ví dụ #74, kiểm #73 đã đóng. Người làm xác nhận [Ready](process/definition-of-ready-done.md); Team Lead xác nhận phân công nếu chưa rõ. Hoàn tất khi đủ Ready và cổng giai đoạn cho phép. Thiếu AC, PA4 cần dùng, quyền hoặc phụ thuộc còn mở thì comment đang chờ gì, nhờ người phụ trách/Team Lead, chưa bắt đầu phần phụ thuộc.

2. **Đọc và chốt phạm vi.** Theo thứ tự STATUS → issue → PA2 liên quan → PA3 → PA4 nếu có → ARCHITECTURE → AGENTS trong thư mục sẽ sửa. Việc #74 truy vết PA1 1.6.2 và slide 08, không cần tự gán FR/TC sản phẩm. Trên issue thật, người làm dùng ô comment để ghi việc sẽ làm, ngoài phạm vi và tài liệu đã đọc. Hoàn tất khi có comment và không còn mâu thuẫn chưa giải quyết. Có lệch PA thì theo [change request](process/change-request.md), không tự chọn phương án.

3. **Đăng kế hoạch.** Comment file dự kiến sửa, cách kiểm từng AC và rủi ro. Ví dụ #74 cần kiểm các template và CODEOWNERS. Người làm đăng; người duyệt kiểm nếu issue cỡ L hoặc chạm xác thực, đồng thời, giao dịch. Hoàn tất khi có kế hoạch, và có phản hồi duyệt nếu thuộc diện phải chờ. Chưa có người duyệt thì nhờ Team Lead chỉ định; không coi im lặng là đồng ý.

4. **Tạo nhánh riêng từ main.** Mở terminal ở gốc repo, chạy lần lượt:

   ```powershell
   git status
   git fetch origin
   git switch main
   git pull --ff-only
   # Nhập tên thật theo quy ước, không nhập tên nhánh của ví dụ đã đóng.
   $workBranch = Read-Host 'Tên nhánh cho issue đang được giao'
   git switch -c $workBranch
   git branch --show-current
   ```

   Người làm chọn `feat|fix|test|docs|chore/CH-<mã>-<mô-tả-tiếng-Anh>` theo [workflow](process/issue-workflow.md). #74 từng nằm trên `chore/phase0`, không tạo lại nhánh này. Hoàn tất khi đang ở nhánh riêng đúng issue. Có thay đổi của người khác hoặc Git từ chối chuyển nhánh/pull thì dừng, giữ nguyên file, nhờ reviewer; không reset hoặc ghi đè.

5. **Triển khai và lưu commit.** Chỉ sửa file thuộc AC. Việc #74 là tài liệu/template, không thêm nghiệp vụ. Người làm chạy kiểm tra liên quan, xem `git diff`, ghi AI-LOG khi dùng AI và chuẩn bị STATUS trong cùng PR. Trước commit chạy `git status`, dùng `git add <đường-dẫn-thật>` từng file rồi `git diff --cached`. Commit theo Conventional Commits, tiếng Anh, kết bằng `Refs #<số-GitHub-thật>`. Hoàn tất khi commit chỉ chứa việc của mình. Thấy lỗi ngoài phạm vi thì ghi đề xuất issue riêng; không dùng `git add .` khi có file của người khác.

   Với issue thật đang làm, nhập thông tin của bạn; lặp hai dòng đầu cho từng file cần stage, đọc diff trước khi commit:

   ```powershell
   $changedPath = Read-Host 'Đường dẫn file của bạn cần stage'
   git add -- $changedPath
   git diff --cached
   $issueNumber = Read-Host 'Số issue GitHub thật đang làm'
   $commitSummary = Read-Host 'Mô tả tiếng Anh, ví dụ docs: clarify setup'
   git commit -m "$commitSummary Refs #$issueNumber"
   git log -1 --oneline
   ```

6. **Kiểm chứng và tự rà.** Chạy đúng thư mục theo [TESTING](TESTING.md). Lập bảng từng AC → file/test/lệnh → kết quả. #74 cần đọc cả template Task, Defect, Change request, PR và CODEOWNERS, không chỉ kiểm file tồn tại. Người làm giữ kết quả thật, số pass/skip và lý do. Hoàn tất khi đủ bằng chứng và không còn lỗi chưa giải quyết. Test hỏng sau hai lần sửa có chủ đích thì dừng theo [blocker](process/blocker-protocol.md); không xóa/nới test. Lệnh không chạy được thì ghi rõ, chưa đánh dấu đạt.

7. **Push và mở PR.** Trên nhánh thật chạy `git push -u origin HEAD`. Trên GitHub chọn Pull requests → New pull request, base `main`, compare nhánh của mình. Đọc Files changed, điền [template](../.github/pull_request_template.md). Ghi `Closes #<số-issue-GitHub-thật>`, FR/UC hoặc lý do không áp dụng, TC chưa gắn nếu chưa có PA4, bảng AC, sai khác và mục AI. Chọn Draft nếu còn điểm cần xác nhận. Người làm hoàn tất khi PR liên kết đúng issue và diff chỉ có phạm vi đã giao. Thiếu quyền push hoặc tạo PR thì nhờ Team Lead; không push main. Không dùng `Closes #74` cho công việc mới.

8. **Đọc CI và sửa.** Trên PR mở Checks, hoặc Actions → lần chạy của PR → job → bước lỗi. CI hiện có backend, frontend, checks và CodeQL. Người làm đọc log, sửa trên cùng nhánh, commit và push thêm; CI chạy lại. Hoàn tất khi các kiểm tra cần thiết xanh trên commit mới nhất. CI đang chạy, thiếu lần chạy hoặc job bị hủy không phải xanh. Lỗi ngoài phạm vi hoặc thiếu quyền thì báo reviewer/Team Lead; không tắt CI. Script kiểm PR chỉ kiểm một số trường, không thay review nội dung.

9. **Nhờ người khác review.** Khi sẵn sàng, bấm Ready for review nếu PR còn Draft; chọn Reviewers theo chủ module hoặc nhờ Team Lead chỉ định. Reviewer xem Files changed, đối chiếu AC/PA, kiểm bằng chứng, ghi Comment / Request changes / Approve. Tác giả trả lời và sửa nhận xét bắt buộc, push thêm rồi nhờ kiểm lại. Hoàn tất khi có ít nhất một approval từ thành viên khác và các yêu cầu sửa đã được giải quyết. Agent tự rà không thay approval. Nếu người duyệt là tác giả, Team Lead chọn người khác.

10. **Merge và đồng bộ Jira.** Người có quyền merge kiểm [điều kiện review/merge](process/review.md), CI mới nhất và DoD rồi dùng Squash and merge theo quy trình. Agent không merge. Nếu ruleset chưa bật, vẫn phải giữ điều kiện bằng kiểm tra của người. PR liên kết đúng thường tự đóng issue sau merge vào main; nếu không, người có trách nhiệm kiểm bằng chứng trước khi đóng. Người làm bàn giao theo bước 11. Jira giữ In Review đến khi đủ DoD và bàn giao, sau đó người được giao đồng bộ Done, kèm link PR. Không thử merge hoặc chuyển trạng thái ví dụ #74.

11. **Bàn giao và nhận việc tiếp.** Người làm đăng comment theo [handoff](process/handoff.md): đã làm, quyết định, giới hạn, cách chạy lại, bẫy và bước tiếp. STATUS và AI-LOG đã cập nhật trong PR; nếu phát sinh sau merge thì đi qua nhánh/PR bổ sung. Người review điền phần kiểm chứng của người trong AI-LOG. Hoàn tất khi có bàn giao và trạng thái hai công cụ khớp. Không coi một issue đã merge là toàn milestone hoặc G0 đã đạt; chỉ nhận việc phụ thuộc khi issue trước đủ bằng chứng và cổng cho phép.

## 6. Dùng Jira và Kanban

Mở site nhóm [campushub.atlassian.net](https://campushub.atlassian.net), chọn project `SCRUM` và bảng công việc. Tên project có thể hiện là “07” theo ghi nhận cũ. Nếu không thấy project hoặc bảng, nhờ Team Lead cấp quyền; không tạo project thay thế.

GitHub giữ code và trao đổi kỹ thuật. Jira giữ trạng thái, hạn và ước lượng. Nhóm yêu cầu mirror 1:1, tức mỗi đầu việc GitHub có một Task Jira có link chéo. Đây là mục tiêu đồng bộ, **chưa có bằng chứng 70 Task đã nhập**: [#79](https://github.com/ltnghia2422-bit/CampusHub/issues/79) còn mở và khóa Jira của #74 còn trống.

Trên issue mới, tra link Jira trong mô tả rồi mở Task, kiểm link GitHub chiều ngược lại. Nếu thiếu khóa/link, nhờ Team Lead hoặc người làm #79 đối chiếu. Không đoán `SCRUM-74` từ GitHub #74, không tạo ticket trùng.

Theo [hướng dẫn nhập](../scripts/import/README.md), trạng thái được ghi nhận là:

| Khi nào | Trạng thái Jira | Ai cập nhật |
|---|---|---|
| Đã có việc, chưa bắt đầu | To Do | Chủ việc hoặc người quản lý board |
| Đạt Ready, đang triển khai | In Progress | Chủ việc |
| Đã mở PR, đang CI/review | In Review | Chủ việc |
| Đạt DoD, đã merge và bàn giao | Done | Người được giao đồng bộ |

Chưa kiểm trực tiếp workflow Jira trong phiên này. Nếu giao diện khác bảng, báo Team Lead xác nhận. Kế hoạch cũ nhắc `Testing` và `Bug`, nhưng không dùng chúng như trạng thái/loại đã có. Hiện hướng dẫn nhập dùng **Task với nhãn defect** cho lỗi. Agent chỉ ghi Jira khi được người điều khiển yêu cầu; không cần hỏi lại cho phạm vi đã được giao rõ.

Milestone M0 nền tảng, M1 danh tính/lát cắt đầu, M2 khám phá/đăng ký, M3 thông báo/vòng đời, M4 chất lượng, M5 demo/PA5. Xem GitHub Issues → Milestones. Tên M5 trên GitHub vẫn có “Triển khai”, không suy ra cloud đã được bỏ chính thức. Cách gắn Fix version hay label trong Jira cần đối chiếu board thực tế với Team Lead, không tự đổi cấu hình.

## 7. Làm việc với coding agent

Giao một issue rõ phạm vi, yêu cầu đọc [AGENTS](../AGENTS.md). Agent phải đọc PA, ghi kế hoạch, kiểm chứng, ghi AI-LOG và bàn giao. Người dùng phải hiểu và chịu trách nhiệm về nội dung nộp. Không đưa bí mật hoặc dữ liệu cá nhân thật vào công cụ AI.

Tự rà của AI là hỗ trợ. Review của người, phê duyệt baseline và nghiệm thu phase gate vẫn do nhóm thực hiện. [CLAUDE](../CLAUDE.md) chỉ import AGENTS; lệnh tắt Claude được giải thích ở [workflow](process/issue-workflow.md). Khi vướng, báo bằng chứng trong issue và hỏi đúng người, không tự mở rộng phạm vi.

Tham khảo thao tác cơ bản trên giao diện: [GitHub Hello World](https://docs.github.com/en/get-started/using-github/hello-world). Khi làm trong repo nhóm, áp dụng điều kiện review/merge của CampusHub ở trên.
