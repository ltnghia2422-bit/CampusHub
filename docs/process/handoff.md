# Bàn giao và đồng bộ trạng thái

Chủ việc đăng một comment trên issue theo mẫu. Ghi đúng đang chờ review hay đã merge, không gọi Draft PR là Done.

```markdown
## Bàn giao
**Đã làm:** <file/thành phần và link PR/commit>
**Bằng chứng:** <AC, kết quả lệnh, CI đúng commit>
**Quyết định và lý do:** <nguồn hoặc phê duyệt>
**Chưa làm / giới hạn:** <phần còn chờ, ai xử lý>
**Chạy lại:** <thư mục và lệnh>
**Bẫy cần tránh:** <...>
**Bước tiếp theo:** <issue / người nhận / cổng cần qua>
**Jira:** <khóa thật, trạng thái hoặc lý do chưa đồng bộ>
```

Cập nhật [STATUS](../STATUS.md) và [AI-LOG](../ai-usage/AI-LOG.md) trong PR trước merge. Reviewer là người điền phần kiểm chứng của người trong AI-LOG. Thông tin mới sau merge đi qua nhánh và PR bổ sung, không push main.

Người được giao đồng bộ Jira đối chiếu link GitHub ↔ Task, giữ In Review khi còn thiếu DoD; chuyển Done sau khi merge, đủ bằng chứng và bàn giao. Không đoán khóa SCRUM từ số GitHub. Thiếu khóa hoặc quyền thì ghi đang chờ Team Lead/người phụ trách #79.

Agent chỉ cập nhật Jira khi người điều khiển yêu cầu rõ. Quyền đã giao trong phiên vẫn có hiệu lực; không hỏi lại cùng thao tác đã được giao. Một comment bàn giao của agent không thay cho nghiệm thu G0 hay approval của người.
