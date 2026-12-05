# Definition of Ready / Definition of Done

## Ready (đủ để bắt đầu)
- Có tiêu chí chấp nhận kiểm chứng được.
- Có truy vết (FR/UC/NFR hoặc mục PA).
- Mọi issue phụ thuộc đã đóng; không có nhãn `blocked` hay `needs-design-change`.
- Có người phụ trách.
- Có đủ môi trường để kiểm chứng mọi AC (Docker, database, dung lượng đĩa, quyền repo).

## Done
- Mọi AC có bằng chứng (test, kết quả lệnh, ảnh chụp).
- Có test cho nhánh nghiệp vụ chính; test cũ vẫn xanh.
- Lệnh kiểm chứng và CI xanh.
- Ít nhất 1 người khác tác giả duyệt PR.
- Không lệch PA2/PA3; nếu lệch đã ghi trong PR và gắn `needs-design-change`.
- Checklist OWASP trong PR nếu chạm xác thực, phân quyền hoặc truy vấn.
- AI-LOG đã ghi; tác giả giải thích được từng dòng nộp.
