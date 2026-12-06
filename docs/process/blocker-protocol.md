# Khi bị chặn

| Tình huống | Chủ việc phải làm | Nhờ ai |
|---|---|---|
| Yêu cầu/thiết kế thiếu hoặc mâu thuẫn | Dừng phần bị ảnh hưởng. Comment mục PA, bằng chứng, ít nhất hai phương án; gắn needs-design-change | Chủ phần thiết kế và Team Lead |
| Phụ thuộc chưa đóng, thiếu quyền/môi trường | Gắn blocked; ghi chờ gì, từ ai, bằng chứng | Chủ issue phụ thuộc, người phụ trách môi trường hoặc Team Lead |
| Test vẫn hỏng sau hai lần sửa có chủ đích | Dừng sửa, ghi lệnh/log, hai giả thuyết đã thử và kết quả; không nới/xóa test | Chủ module và reviewer |
| Lỗi ngoài phạm vi | Ghi issue type:defect hoặc đề xuất needs-triage khi chưa được giao quyền tạo | Team Lead phân loại |

Không dán bí mật, token, mật khẩu hoặc dữ liệu cá nhân vào log. Không tự đi vòng gate, thay database bằng SQLite hoặc tắt CI. Thiếu quyền gắn nhãn thì ghi nội dung đề nghị và nhờ Team Lead; không tuyên bố đã gắn.

Gỡ blocker khi có bằng chứng lý do chặn đã hết. Chủ việc đối chiếu lại Ready và cổng kế hoạch trước khi tiếp tục. Nếu được giao nhiều phần độc lập, có thể hoàn thành phần đủ căn cứ; ghi riêng phần bị chặn.

Lỗi cần Jira dùng Task nhãn defect theo ghi nhận trong [hướng dẫn nhập](../../scripts/import/README.md); loại Bug và workflow trực tiếp chưa được xác minh. Nếu board thực tế khác, Team Lead xác nhận trước khi thay tài liệu.
