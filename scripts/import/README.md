# Nhập issue hàng loạt

Claude không ghi được vào repo GitHub của Team Lead (bị chặn 403) nên không tự tạo issue được. Hai file sau thay cho việc đó.

1. **GitHub**: người có quyền ghi vào `ltnghia2422-bit/CampusHub` chạy `python create_github_issues.py` để xem thử, rồi thêm `--apply` (cần `gh auth login`). Script tạo nhãn, 6 milestone và các issue còn thiếu từ `issues.json` (70 `CH-xxx` + 9 `P0-xx`).
2. **Jira**: Jira → Filters/⋯ → Import issues from CSV → chọn `jira-import.csv`. Ánh xạ cột: Summary, Issue Type, Parent (khóa Epic), Assignee (theo tên hiển thị), Labels (mốc M0–M5), Original Estimate, Description. 10 Epic đã tạo sẵn: SCRUM-46…55.

Ghi chú: project SCRUM chỉ có trạng thái To Do / In Progress / In Review / Done và loại Epic/Task/Story/Subtask (không có Bug, không có "Testing"); lỗi dùng Task có nhãn `defect`.
