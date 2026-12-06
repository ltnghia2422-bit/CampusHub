# Nhập backlog GitHub và Jira

Đây là công cụ cho người được giao quản trị backlog. Thành viên làm issue thông thường **không chạy import**. Ngày 2026-12-06 đã đọc được 70 CH và chín P0 trên GitHub; không tạo lại chúng.

## GitHub

Từ gốc repo, `python scripts/import/create_github_issues.py` chỉ in kế hoạch từ issues.json. Chế độ xem thử không đọc danh sách hiện có để lọc, nên số “sẽ tạo” không có nghĩa repo thiếu issue.

Chỉ người được giao rõ việc nhập mới dùng `--apply`, sau khi kiểm quyền gh và diff nguồn. Script ghi nhãn/milestone, kiểm tiêu đề để bỏ qua issue đã có, không phải công cụ cập nhật AC của issue cũ. Không dùng nó để thực thi thay đổi cloud trong ghi chú backlog.

Quyền connector và GitHub CLI khác nhau. Connector có thể đọc nhưng ghi bị 403; gh cần tài khoản có quyền write và mạng. Không khẳng định repo thiếu quyền chỉ từ một công cụ bị chặn.

## Jira

[#79, P0-09](https://github.com/ltnghia2422-bit/CampusHub/issues/79) theo dõi nhập CSV và link chéo. File jira-import.csv là dữ liệu chuẩn bị, không chứng minh đã nhập thành công.

Người được giao mở Jira project SCRUM, tìm mục nhập CSV của giao diện quản trị đang có. Ánh xạ Summary, Issue Type, Parent, Assignee, Labels, Original Estimate, Description theo file. Nếu không thấy import hoặc thiếu quyền, nhờ Team Lead; không tạo project thay thế hoặc nhập thử lên board thật.

Ghi nhận trong lần chuẩn bị trước: 10 Epic SCRUM-46…55 đã tạo; Task cho CH chưa xác minh nhập đủ. Workflow ghi nhận To Do / In Progress / In Review / Done, loại Epic/Task/Story/Subtask. Không có Bug hoặc Testing được xác minh; lỗi dùng Task nhãn defect. Phiên #97 chưa truy cập trực tiếp Jira, cần đối chiếu trước thao tác.

Sau nhập, đối chiếu từng CH ↔ GitHub # ↔ khóa Jira thật, ghi link hai chiều và tránh ticket trùng. Không suy ra SCRUM từ số CH/GitHub. Cách dùng board ở [START-HERE](../../docs/START-HERE.md), quyền đồng bộ ở [handoff](../../docs/process/handoff.md).
