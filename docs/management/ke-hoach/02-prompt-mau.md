# CampusHub — Bộ prompt mẫu (dán vào Claude Code hoặc chat này)

Thay phần trong `<...>`. Prompt giả định Claude có repo `ltnghia2422-bit/CampusHub` (đọc/ghi tùy quyền) và connector Jira (project SCRUM). Mọi prompt đều kèm nguyên tắc: **bám slide và PA; chỗ nào khác phải nói rõ**; việc ghi/tạo/chuyển trạng thái chỉ làm khi bạn đồng ý.

## P1 — Bắt đầu làm một issue
```
Tôi làm issue GitHub #<số> (Jira SCRUM-<số>).
1. Đọc issue, các FR/UC/BR/NFR được nêu trong PA2 và phần thiết kế tương ứng trong PA3 (class, bảng, sequence), cùng các TC liên quan trong PA4.
2. Tóm tắt cho tôi: phạm vi, tiêu chí chấp nhận, issue phụ thuộc đã xong chưa, chỗ PA nào mâu thuẫn hoặc thiếu (nếu có thì dừng lại hỏi).
3. Đề xuất kế hoạch ngắn (file nào, test nào) rồi chờ tôi gật đầu.
4. Sau khi tôi đồng ý: tạo nhánh feat/SCRUM-<số>-<mô-tả>, code + test cùng lúc theo kiến trúc phân lớp router→service→repository, type hints đầy đủ, chạy ruff/mypy/pytest (hoặc eslint/tsc/vitest).
5. Báo rõ chỗ nào làm khác PA hoặc slide. Chưa mở PR cho tới khi tôi duyệt.
```

## P2 — Chuẩn bị và tự kiểm tra PR
```
Kiểm tra nhánh hiện tại của issue #<số> theo Definition of Done: tiêu chí chấp nhận, test, ruff/mypy/eslint/tsc, truy vết FR/UC, an toàn (OWASP A01/A05/A07 nếu liên quan), có thay đổi nào lệch PA2/PA3 không.
Liệt kê lỗi theo mức nghiêm trọng, đề xuất sửa. Nếu ổn, soạn mô tả PR: tiêu đề [SCRUM-<số>] ..., "Closes #<số>", danh sách FR/UC, cách kiểm thử, mục dùng AI. Chưa tạo PR khi tôi chưa bảo.
```

## P3 — Đối chiếu PA (trước và sau khi làm)
```
Đối chiếu phần <module hoặc UC-xx / FR-xx> giữa PA2, PA3, PA4 và code hiện tại.
Trả bảng: yêu cầu → thiết kế (CMP/Cxx/bảng) → issue/PR → TC → trạng thái (Có/Thiếu/Lệch). Chỉ ra mâu thuẫn giữa các PA và giữa PA với slide. Không sửa PA; nếu cần sửa thì viết đề xuất thay đổi baseline (P6).
```

## P4 — Cập nhật tiến độ cuối buổi
```
Tôi vừa làm: <mô tả ngắn / PR #...>. Hãy:
1. Đối chiếu với Jira (SCRUM-<số>) và GitHub issue/PR, cho tôi biết trạng thái đề xuất mới (In Progress / In Review / Testing / Done) và lý do.
2. Soạn bình luận cập nhật (đã làm, còn lại, vướng mắc, giờ còn lại).
3. Hỏi tôi xác nhận rồi mới chuyển trạng thái/đăng bình luận.
```

## P5 — Báo cáo tuần (họp tuần, slide 00)
```
Soạn báo cáo tuần W<nn> (từ <ngày> đến <ngày>) cho docs/management/weekly/W<nn>-status.md từ Jira project SCRUM và GitHub:
- Với mỗi thành viên: đã làm, sẽ làm trước họp sau, vướng mắc/rủi ro (3 câu hỏi của slide 00), kèm link issue/PR.
- Tiến độ theo milestone và epic (số issue Done/tổng, giờ còn lại), issue trễ hạn hoặc bị chặn.
- Rủi ro đang mở và đề xuất xử lý; thay đổi so với kế hoạch.
Chỉ đọc dữ liệu, xuất file nháp để tôi chỉnh.
```

## P6 — Phát hiện lệch PA / đề xuất đổi baseline (PA1: phân tích tác động + biểu quyết đa số + PR)
```
Khi làm <issue> tôi thấy <mô tả lệch>. Viết đề xuất thay đổi baseline gồm: nội dung PA hiện tại (trích mục), vấn đề, phương án, phân tích tác động (FR/UC/thiết kế/TC/lịch), phương án khuyến nghị, nội dung cần sửa trong PA nào. Gắn nhãn needs-design-change. Chưa sửa tài liệu.
```

## P7 — Kiểm tra mốc (cuối milestone)
```
Kiểm tra milestone M<n>: so điều kiện xong trong kế hoạch với thực tế (issue đóng, CI xanh trên main, chạy thử luồng chính). Liệt kê việc còn thiếu, ma trận phủ FR Must, rủi ro cho milestone kế tiếp, và đề xuất điều chỉnh thứ tự/phạm vi.
```

## P8 — Báo lỗi từ kết quả test
```
Test <TC-xx hoặc tên test> thất bại: <log>. Phân tích nguyên nhân, xác định thuộc FR/UC nào, đề xuất mức nghiêm trọng theo bảng PA4 (Critical/High/Medium/Low), soạn nội dung GitHub issue type:defect và Jira Bug (bước tái hiện, kỳ vọng, thực tế, TC liên quan). Chưa tạo khi tôi chưa duyệt.
```

## P9 — Ghi AI-LOG
```
Soạn dòng AI-LOG cho phiên làm việc vừa rồi (issue/PR <...>): công cụ, mục đích, phần nào AI sinh, phần tôi đã sửa/kiểm chứng, cách kiểm chứng (test nào). Viết theo định dạng docs/ai-usage/AI-LOG.md. Nhắc tôi đọc lại để đảm bảo giải thích được từng dòng.
```

## P10 — Tạo issue/ticket hàng loạt (chỉ dùng sau khi bạn duyệt kế hoạch)
```
Theo 01-danh-sach-issue.md đã duyệt, tạo cho epic/milestone <...>: nhãn, milestone, issue GitHub (thân theo mẫu mục 2.4) rồi Jira Epic/Task tương ứng có link chéo. Trước khi tạo, in danh sách sẽ tạo (tiêu đề, chủ, milestone) để tôi xác nhận; sau khi tạo, in bảng ID tạm → số GitHub → khóa Jira.
```

## P11 — Chuẩn bị PA5 (khi tới giai đoạn này; PA5 hiện TBD)
```
Từ GitHub (PR, review, CI), Jira (issue, bug) và kết quả test, gom bằng chứng cho từng mục PA5: cấu trúc mã nguồn, trạng thái tính năng theo UC (Done/Partial/Not done), số PR và review, static analysis, sai khác so với PA3, bảng thực thi test và danh sách lỗi, AI log. Điền vào mẫu PA5 bản nháp và đánh dấu mục còn thiếu bằng chứng.
```

## JQL hữu ích (Jira)
- Việc của tôi chưa xong: `project = SCRUM AND assignee = currentUser() AND statusCategory != Done ORDER BY due`
- Trễ hạn: `project = SCRUM AND statusCategory != Done AND due < now()`
- Đang bị chặn: `project = SCRUM AND labels = blocked AND statusCategory != Done`
- Tiến độ milestone: `project = SCRUM AND fixVersion = "M1"`
- Lỗi mở nghiêm trọng: `project = SCRUM AND issuetype = Bug AND statusCategory != Done AND priority in (Highest, High)`
