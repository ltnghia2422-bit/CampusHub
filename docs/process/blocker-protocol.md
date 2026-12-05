# Khi bị chặn

| Tình huống | Việc phải làm |
|---|---|
| Yêu cầu/thiết kế mâu thuẫn hoặc thiếu | Dừng. Comment: mục PA liên quan, trích dẫn, ít nhất 2 phương án. Gắn `needs-design-change` |
| Phụ thuộc chưa đóng, thiếu quyền | Gắn `blocked`, ghi đang chờ gì, từ ai |
| Test hỏng sau 2 lần sửa có chủ đích | Dừng, dán log và giả thuyết. Không nới hay xóa test |
| Thấy lỗi ngoài phạm vi | Tạo issue `type:defect`, không sửa lan |

Không tự đi vòng. Gỡ nhãn khi lý do chặn đã hết.
