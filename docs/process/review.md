# Review và merge PR

Tác giả tự rà trước, sau đó nhờ **ít nhất một thành viên khác** review. Agent hỗ trợ đọc diff, không thay approval của người. Team Lead chỉ định reviewer nếu chưa có người hoặc chủ module cũng là tác giả. CODEOWNERS trong repo chỉ là gợi ý trách nhiệm, không chứng minh quyền/approval đã đủ.

## Người làm và reviewer

1. Tác giả điền PR template, bảng AC, kết quả lệnh, sai khác và AI-LOG; giữ Draft nếu chưa sẵn sàng.
2. Khi sẵn sàng, tác giả chọn Ready for review và request reviewer qua giao diện PR. Thiếu quyền thì nhờ Team Lead.
3. Reviewer đọc Files changed, PA và AC, kiểm ranh giới module, quyền backend, transaction/row lock khi liên quan, test có kết quả mong đợi độc lập, không secret và không mở rộng phạm vi.
4. Reviewer ghi rõ nhận xét **phải sửa** hoặc **gợi ý**. Dùng Request changes khi còn lỗi bắt buộc; Approve khi đủ bằng chứng.
5. Tác giả trả lời, sửa trên cùng nhánh, push commit mới, nhờ reviewer kiểm lại phần đổi. Giữ liên kết các comment để làm bằng chứng PA5.

Review nhỏ và sớm theo slide 08. Coverage là số liệu tham khảo, không có ngưỡng phần trăm trong cấu hình hiện tại. CI và script kiểm mô tả PR không thay cho đọc nội dung.

## Trước khi người có quyền merge

- PR không còn Draft; base đúng main, diff đúng issue.
- AC và lệnh kiểm chứng đủ, CI xanh trên commit mới nhất.
- Có approval của người khác và không còn yêu cầu sửa bắt buộc.
- Không có phụ thuộc, thiết kế hoặc change request chưa giải quyết trong phần sắp merge.
- AI-LOG, STATUS, truy vết liên quan và checklist PR đã cập nhật.

Thực tế PR #80–#82 dùng **merge commit**; lệnh minh họa cho kiểu này là `gh pr merge <số-PR> --merge`, không phải chỉ dẫn để agent thực thi. Squash trong đề xuất cũ chưa phải quy định đã duyệt; kiểu merge chung còn chờ Team Lead chốt trong [ADR-006](../adr/ADR-006-repo-workflow.md) và [DEVIATIONS](../DEVIATIONS.md).

Người có quyền thực hiện theo kiểu merge được Team Lead xác nhận trong PR rồi kiểm kết quả và bàn giao. Agent không tự merge, approve hoặc đóng issue ngoài quyền đã giao. Nếu thiếu quyền merge hoặc cấu hình bảo vệ main chưa bật, nhờ Team Lead; không bỏ qua điều kiện review.

PR #80–#82 đã merge khác quy định peer review của PA1. Đây là sai khác lịch sử ở [DEVIATIONS](../DEVIATIONS.md), không phải tiền lệ cho PR mới.
