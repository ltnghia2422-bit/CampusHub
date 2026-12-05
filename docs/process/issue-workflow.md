# Quy trình cho một issue (10 bước)

| Bước | Việc | Cổng (không qua thì dừng) |
|---|---|---|
| 1 Chọn | Lấy issue đạt [DoR](definition-of-ready-done.md) | DoR đạt |
| 2 Đọc | Theo `AGENTS.md` mục 3 | Comment tóm tắt phạm vi trên issue |
| 3 Kế hoạch | Comment kế hoạch: file, test, rủi ro | Cỡ L, hoặc chạm xác thực/đồng thời/giao dịch: **chờ người duyệt** |
| 4 Triển khai | Nhánh riêng từ `main`, test viết cùng code | Không mở rộng phạm vi |
| 5 Kiểm thử | Lệnh ở `AGENTS.md` mục 7, giữ lại kết quả thật | Mọi lệnh xanh |
| 6 Tự rà | Từng AC ↔ bằng chứng; đối chiếu PA; checklist bảo mật | Bảng đầy đủ |
| 7 PR | Theo template | CI xanh |
| 8 Review | [Người khác duyệt](review.md) | 1 approval |
| 9 Merge | Người merge (squash), xóa nhánh | – |
| 10 Đóng | Đóng issue, cập nhật STATUS, AI-LOG, Jira, [bàn giao](handoff.md) | Có comment bàn giao |

Trước mỗi commit chạy `git status`: chỉ stage đúng file của mình; thay đổi không phải của mình thì giữ nguyên và báo.

## Nhánh, commit, PR
- Nhánh: `feat|fix|test|docs|chore/CH-<số>-<mô-tả>` (issue Phase 0: `chore/phase0`). Khóa Jira ghi trong thân issue/PR.
- Commit: Conventional Commits, tiếng Anh ngắn, kết bằng `Refs #<số issue GitHub>`.
- Một issue một PR, cố giữ dưới khoảng 400 dòng đổi.
- Số issue GitHub (`#12`) khác mã backlog (`CH-012`). PR dùng `Closes #<số GitHub>`; tra bằng `gh issue list --search "[CH-012]"`.

Vướng ở bất kỳ bước nào: [blocker-protocol.md](blocker-protocol.md).
