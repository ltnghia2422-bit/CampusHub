# Đọc kế hoạch theo trạng thái tài liệu

Các kế hoạch và prompt dưới đây ghi lại quá trình chuẩn bị ngày 2026-12-05. Chúng có số liệu và chỉ dẫn tại thời điểm đó. **Không chạy lại prompt lịch sử để tạo issue, merge PR hoặc bỏ qua gate.**

| File | Mục đích và cách đọc hiện nay |
|---|---|
| [00-ke-hoach-tong-the](00-ke-hoach-tong-the.md) | Bản đồ mốc và nguồn, dẫn về quy trình đang dùng |
| [01-danh-sach-issue](01-danh-sach-issue.md) | Backlog gốc 70 CH; đối chiếu issue GitHub trước nhận việc. Không dùng ghi chú local làm phê duyệt baseline |
| [02-prompt-mau](02-prompt-mau.md) | Prompt ngắn dùng quy trình chính thức, không đặt luật riêng |
| [03-de-xuat-nen-tang-phase0](03-de-xuat-nen-tang-phase0.md) | Lịch sử đề xuất, tiêu chí G0 §9; đối chiếu STATUS và bằng chứng thực tế |
| [04-AGENTS.md.draft](04-AGENTS.md.draft) | Chỉ đường tới AGENTS hiện hành, không còn bản luật song song |
| [05-prompt-thuc-thi-phase0](05-prompt-thuc-thi-phase0.md) | Lịch sử cách chia chặng; không dùng cho công việc mới |
| [06-prompt-claude-code-phase0](06-prompt-claude-code-phase0.md) | Lệnh giao việc Phase 0 cũ; các quyền một lần không áp dụng sang phiên mới |

Các file prompt 07, 08, 09 đang có ở máy khảo sát nhưng chưa được Git theo dõi. Phiên #97 không sửa hoặc đưa chúng vào PR. Nhánh mới clone không được giả định có các file này.

## Nguồn cần dùng khi làm việc

- Trạng thái: [STATUS](../../STATUS.md), issue/PR trực tiếp.
- Bắt đầu: [START-HERE](../../START-HERE.md), [Ready / Done](../../process/definition-of-ready-done.md).
- Git và PR: [workflow](../../process/issue-workflow.md), [review](../../process/review.md).
- Jira: [hướng dẫn nhập](../../../scripts/import/README.md), #79; chưa xác minh nhập đủ Task hoặc khóa SCRUM.
- Quyết định chưa chốt: [DEVIATIONS](../../DEVIATIONS.md), không tự sửa PA.
- Agent: [AGENTS](../../../AGENTS.md), không lấy prompt làm nguồn quy tắc.

Kế hoạch cũ nhắc cloud, Testing, Bug, nhánh SCRUM và trạng thái repo chỉ có khung ban đầu. Những mô tả này không phải hướng dẫn vận hành hiện tại. Không xóa lịch sử, dùng Git history để tra bản trước khi rút gọn nội dung.
