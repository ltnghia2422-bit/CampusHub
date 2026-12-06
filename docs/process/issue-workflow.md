# Quy trình một issue

Đây là nguồn chính thức về trình tự và quy ước Git cho người và agent. Người mới xem [START-HERE](../START-HERE.md) để biết thao tác giao diện. Yêu cầu và thiết kế vẫn lấy từ PA, không lấy từ hướng dẫn này.

| Bước | Chủ trách nhiệm và việc làm | Điều kiện chuyển tiếp |
|---|---|---|
| 1. Chọn | Chủ việc đọc [Ready](definition-of-ready-done.md), kiểm trực tiếp phụ thuộc, cổng giai đoạn và phân công | Mọi phụ thuộc đã đóng, đủ Ready |
| 2. Đọc | Theo AGENTS mục 3; comment tóm tắt phạm vi, ngoài phạm vi và nguồn liên quan trên issue | Không có mâu thuẫn chưa xử lý |
| 3. Kế hoạch | Comment file, cách kiểm AC và rủi ro | Cỡ L hoặc chạm xác thực/đồng thời/giao dịch: chờ người duyệt, trừ phê duyệt rõ đã có cho cùng phạm vi |
| 4. Triển khai | Chủ việc tạo nhánh từ main; sửa và viết test đúng phạm vi | Không ghi đè việc của người khác |
| 5. Kiểm chứng | Chạy [TESTING](../TESTING.md), giữ log và số pass/fail/skip | Kết quả thật; lệnh bị chặn ghi rõ, không đánh dấu đạt |
| 6. Tự rà | Chủ việc đối chiếu AC ↔ bằng chứng, PA và checklist liên quan | Bảng đủ, không còn lỗi bắt buộc chưa xử lý |
| 7. PR | Push nhánh, mở PR theo template; cập nhật STATUS, AI-LOG trong PR | Diff đúng phạm vi; theo dõi CI trên commit mới nhất |
| 8. Review | Nhờ người khác theo [review](review.md), sửa và push trên cùng nhánh | CI xanh và ít nhất một approval của người khác |
| 9. Merge | Người có quyền kiểm DoD, dùng kiểu merge được Team Lead xác nhận trong PR theo [review](review.md) | Không còn blocker; agent không merge |
| 10. Bàn giao | Chủ việc comment [handoff](handoff.md); người được giao đồng bộ Jira | Có bằng chứng merge, bàn giao và trạng thái khớp |

Không cần chờ CI xanh để mở **Draft PR** cho người xem sớm. Chưa đủ kiểm chứng thì giữ Draft, nêu rõ việc còn chờ; chưa được merge hoặc gọi Done. Thiếu quyền tạo PR, request review hoặc gắn nhãn thì nhờ Team Lead.

## Nhánh, commit và PR

- Nhánh thông thường: `feat|fix|test|docs|chore/CH-<mã>-<mô-tả-tiếng-Anh>`.
- Một issue một PR. Ngoại lệ lịch sử Phase 0 dùng `chore/phase0` và PR gộp #80; không tự áp dụng lại.
- Nhánh `docs/rewrite-onboarding` của #97 là tên được người giao việc yêu cầu riêng, không đổi quy ước chung.
- Commit theo Conventional Commits, tiếng Anh ngắn, kết bằng `Refs #<số-issue-GitHub>`.
- PR ghi `Closes #<số-GitHub>`; số này không phải khóa Jira hoặc mã CH. Ghi Jira trong thân khi đã xác minh.
- Cố giữ PR nhỏ, khoảng dưới 400 dòng thay đổi. Việc viết lại tài liệu nhiều file phải giải thích phạm vi và bảng file trong PR.
- Trước commit chạy `git status`, stage từng file của mình rồi đọc `git diff --cached`.
- Không push main, force-push, tự approve hoặc agent tự merge. Không dùng reset để xóa việc người khác.
- Muốn cập nhật main vào nhánh đang làm, dùng merge và nhờ hỗ trợ nếu xung đột; không viết lại nhánh đã push bằng force-push.

## Công cụ hỗ trợ

GitHub UI đủ để đọc issue, mở PR, xem Checks và review. GitHub CLI là tùy chọn, cần `gh auth login`. Tra mã bằng `gh issue list --repo ltnghia2422-bit/CampusHub --state all --search "CH-012 in:title"`, sau đó kiểm đúng tiêu đề trước khi dùng số.

`python scripts/status.py` chỉ gợi ý tiến độ và việc có phụ thuộc đã đóng. Script không kiểm đủ Ready, nhãn needs-design-change, phê duyệt kế hoạch hoặc phase gate. Không dùng nó làm lệnh cho phép triển khai.

Claude Code có các lệnh tắt trong `.claude/skills/`: `/start-issue`, `/finish-issue`, `/pa-check`, `/handoff`. Hook trong `.claude/settings.json` là hàng rào phụ, không thay CI, quyền GitHub hoặc quy tắc AGENTS. Không lách hook. Codex vẫn theo cùng quy trình.

Jira giữ trạng thái được ghi nhận To Do → In Progress → In Review → Done. Chưa có cột Testing được xác minh. Agent chỉ ghi Jira khi người điều khiển đã yêu cầu. Xem [START-HERE](../START-HERE.md) và [hướng dẫn nhập](../../scripts/import/README.md).

Vướng ở bất kỳ bước nào: [blocker-protocol](blocker-protocol.md). Quyết định sai khác: [DEVIATIONS](../DEVIATIONS.md).
