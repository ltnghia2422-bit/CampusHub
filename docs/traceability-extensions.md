# Truy vết tính năng mở rộng (sau MVP)

`docs/traceability.md` do `scripts/trace.py` sinh cho FR Must của PA2 (FR-01..FR-54) và không sửa tay. Các yêu cầu dưới đây nằm ngoài MVP nên ghi riêng ở đây. Nguồn: `docs/Additional/Tính năng nâng cao.pdf` và `CampusHub_Tasks.docx` (kế hoạch mở rộng sau MVP, bản 2). Thay đổi baseline đi qua change request #180.

| Mã | Nguồn | Liên kết PA2 | Tính năng | Issue | PR | Trạng thái |
|---|---|---|---|---|---|---|
| FR-57 | PA2 (Could, "không thuộc MVP ban đầu") và tài liệu nâng cao | FR-57 | F09-A: To-Do theo học kỳ / năm học | #182 | #183 | Backend và trang `/student/todos` xong; chưa nghiệm thu đầy đủ |
| FR-57.1 | Chỉ tài liệu nâng cao (không có trong PA2) | thuộc FR-57 | Nút Lưu vào To-Do ở SCR-04, gắn `relatedEventId` | #182 | #183 | API và `SaveToTodoButton` xong; **chưa gắn vào SCR-04** vì màn hình chưa có trên `main` (#110) |
| FR-63 | Chỉ tài liệu nâng cao (PA2 dừng ở FR-62) | BR-18, AC-F01-3 | F01-EXT: khóa đăng nhập tạm thời sau 5 lần sai | #181 | – | Chưa có code, chờ duyệt kế hoạch (AGENTS §6) |
| FR-63.1 | Chỉ tài liệu nâng cao (PA2 dừng ở FR-62) | BR-18, AC-F01-3 | F01-EXT: hai cột trên `users`, thông báo thời gian chờ ở SCR-01 | #181 | – | Chưa có code |

Ghi chú:
- FR-63 và FR-63.1 là mã hợp lệ của tài liệu nâng cao bản 2, không phải mã của PA2 gốc. Chúng liên kết BR-18 và AC-F01-3 của PA2.
- Chưa có TC PA4 cho các mã này (PA4 B03 loại lockout). Test hiện có của F09-A nằm ở `back-end/tests/integration/test_todos.py` và `front-end/tests/Todos.test.tsx`.
- Tham số lọc: tài liệu viết `academic_year`, API chung dùng `academicYear`; endpoint To-Do nhận cả hai.
