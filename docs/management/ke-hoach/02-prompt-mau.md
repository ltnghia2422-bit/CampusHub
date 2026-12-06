# Prompt hỗ trợ công việc

Dùng cho issue thật đã được giao. Thay các chỗ trong ngoặc bằng thông tin đã xác minh. Prompt chỉ dẫn về quy trình, không tạo thêm quyền hoặc cổng mới.

## Làm một issue

```text
Làm issue GitHub #<số thật> của CampusHub theo AGENTS.md.
Đọc STATUS, issue và phụ thuộc, PA liên quan, ARCHITECTURE và AGENTS lồng.
Comment phạm vi và kế hoạch theo docs/process/issue-workflow.md.
Giữ đúng cổng duyệt và quyền đã được giao. Không đổi PA hoặc sửa ngoài AC.
Chạy docs/TESTING.md, ghi bằng chứng thật, AI-LOG và STATUS.
Chuẩn bị PR theo template, không approve hoặc merge.
Báo phần đã kiểm, phần còn chờ và hướng bàn giao.
```

## Kiểm PR hoặc đối chiếu PA

```text
Rà PR #<số thật> theo docs/process/review.md và DoD.
Đối chiếu từng AC với diff, PA và bằng chứng đúng commit.
Nêu lỗi phải sửa, gợi ý, lệnh chưa chạy và chỗ thiếu tài liệu.
Không tự approve/merge, không sửa baseline.
```

## Báo cáo tuần hoặc đồng bộ Jira

```text
Đọc GitHub và Jira của <tuần/issue thật>.
Soạn trạng thái có bằng chứng, nêu link thiếu hoặc trạng thái chưa kiểm.
Theo docs/process/handoff.md. Chỉ ghi/chuyển Jira nếu tôi đã giao rõ thao tác đó.
Không đoán khóa SCRUM hoặc tạo Task trùng; Jira hiện được ghi nhận có bốn trạng thái,
lỗi dùng Task nhãn defect, cần kiểm trực tiếp trước khi cập nhật.
```

Báo cáo tuần: [weekly](../weekly/README.md). Sai khác: [DEVIATIONS](../../DEVIATIONS.md). Tra cứu Jira bằng `project = SCRUM AND assignee = currentUser() AND statusCategory != Done` nếu giao diện hỗ trợ JQL. Chưa xác minh JQL/Fix version trên board hiện tại; không coi lỗi truy vấn là mất dữ liệu.
