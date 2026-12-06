# Điều kiện bắt đầu và hoàn tất

## Ready: đủ để bắt đầu

Chủ việc kiểm các điều sau trước khi sửa:

- Có người phụ trách và tiêu chí chấp nhận kiểm chứng được.
- Có truy vết FR/UC/NFR hoặc mục PA phù hợp; việc quản trị ghi lý do không áp dụng FR/TC.
- Đã đọc đủ nguồn liên quan; có PA4 đã điền nếu AC cần mã/chi tiết TC.
- Mọi issue phụ thuộc đã đóng và có bằng chứng; không có blocker hoặc sai khác thiết kế chưa giải quyết.
- Cổng giai đoạn cho phép; không lấy trạng thái đóng của issue làm bằng chứng G0 đã đạt.
- Có môi trường và quyền để kiểm chứng AC. Thiếu phần nào thì ghi rõ, chỉ chuẩn bị phần độc lập đã được giao.

Kế hoạch phải được duyệt trước triển khai nếu thuộc diện tại [workflow](issue-workflow.md). Không tự coi Ready là phê duyệt kế hoạch.

## Done: hoàn tất có bằng chứng

- Mỗi AC có bằng chứng và kết quả thật, không chỉ đánh dấu checkbox.
- Có test cho nhánh nghiệp vụ chính khi đổi code; test cũ vẫn đạt.
- Các lệnh [TESTING](../TESTING.md) và CI trên commit mới nhất đạt; công bố số skip và giới hạn.
- Ít nhất một thành viên khác tác giả approve, yêu cầu sửa bắt buộc đã giải quyết.
- Đúng PA2/PA3; thay đổi baseline có phân tích và phê duyệt theo [change request](change-request.md). Chỉ gắn nhãn sai khác chưa đủ để merge.
- Checklist OWASP trong PR được kiểm khi chạm xác thực, phân quyền hoặc SQL.
- AI-LOG đã ghi nếu dùng AI; phần kiểm chứng của người do người điền, tác giả giải thích được nội dung nộp.
- Người có quyền đã merge, có comment bàn giao và STATUS; Jira được người được giao đồng bộ khi có quyền.

Trước merge, reviewer kiểm các mục chất lượng làm điều kiện merge; sau merge mới hoàn tất bằng chứng bàn giao và đồng bộ. Draft PR chỉ là kết quả chuẩn bị để review. Thiếu CI, thiếu approval hoặc test bị chặn thì ghi trạng thái còn chờ, không nói issue đạt Done.

Milestone và phase gate có nghiệm thu riêng, không tự đạt chỉ vì một PR đã merge. Tiêu chí PA4 cụ thể phải lấy từ bản nhóm đã nộp; con số gợi ý trong mẫu chưa thay thế baseline.
