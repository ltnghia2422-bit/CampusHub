# AGENTS.md: Quy tắc cho coding agent

Dùng file này làm nguồn quy tắc chung. Đọc AGENTS lồng trong thư mục sẽ sửa để lấy bổ sung riêng. CLAUDE chỉ import AGENTS. Đọc [mục lục](docs/README.md) khi cần tìm hướng dẫn.

## 1. Giữ phạm vi dự án
- Chỉ làm CampusHub MVP F01–F07 theo Waterfall có phase gate.
- Giữ React 18/Vite/TypeScript/Tailwind, FastAPI/Pydantic/SQLAlchemy/Alembic, PostgreSQL 15.
- Không làm F08–F11 hoặc email FR-44 trong MVP.
- Không thiết kế lại sản phẩm, đổi kiến trúc/công nghệ hoặc mở rộng AC.
- Ghi lý do mọi thư viện mới trong PR; không thêm thư viện để né thiết kế.

## 2. Đối chiếu nguồn sự thật
- Ưu tiên PA2 (FR/NFR/BR/UC), PA3 (thiết kế), PA4 (TC), issue, rồi code.
- Lấy mã UC theo tiêu đề đặc tả PA2 §7, không theo readme module cũ.
- Dùng PA1 và slide làm chuẩn phương pháp; đối chiếu [sai khác](docs/DEVIATIONS.md).
- Không sửa PA baseline trong `docs/PA*`.
- Khi thiếu hoặc mâu thuẫn yêu cầu/thiết kế, dừng phần bị ảnh hưởng, nêu mục PA và phương án theo [blocker](docs/process/blocker-protocol.md).
- Đưa thay đổi baseline qua [change request](docs/process/change-request.md); không tự coi ngoại lệ hoặc Proposed là phê duyệt.
- Không tự đặt mã TC. Nhờ cung cấp PA4 đã điền khi cần; bản này chưa có trong repo.

## 3. Đọc trước khi bắt đầu
- Đọc STATUS → issue (AC, phụ thuộc, truy vết) → PA2 liên quan → PA3 liên quan → PA4 nếu có → ARCHITECTURE → AGENTS lồng.
- Kiểm trực tiếp mọi issue phụ thuộc đã đóng; nếu còn mở, dừng và báo.
- Kiểm [Ready](docs/process/definition-of-ready-done.md) và cổng giai đoạn, không chỉ dựa vào script gợi ý việc.
- Chạy `git status`, xem nhánh/remote; giữ nguyên thay đổi không thuộc mình.
- Đọc [workflow](docs/process/issue-workflow.md); comment phạm vi và kế hoạch trước khi sửa.
- Chờ người duyệt kế hoạch nếu issue cỡ L hoặc chạm xác thực/đồng thời/giao dịch, trừ khi đã có phê duyệt rõ trong phiên cho đúng phạm vi đó.

## 4. Giữ an toàn Git và phạm vi
- Chỉ sửa code/test/tài liệu thuộc issue; cập nhật STATUS, AI-LOG và truy vết khi liên quan.
- Tạo nhánh từ main theo quy ước trong workflow; một issue một PR, ngoại lệ lịch sử Phase 0 gộp một PR.
- Dùng Conventional Commits bằng tiếng Anh, kết bằng `Refs #<số-issue-GitHub>`.
- Trước commit, chỉ stage file của mình, đọc diff đã stage.
- Không push main, force-push, tự approve hoặc merge PR.
- Không tự đóng issue nếu chưa được giao rõ và chưa có bằng chứng.
- Không sửa `.env`, secret, CI hoặc bảo vệ nhánh nếu issue không yêu cầu.
- Không đọc hoặc đưa bí mật/dữ liệu cá nhân thật vào công cụ AI; dùng `.env.example`.
- Không ghi đè thay đổi của người khác; báo khi gặp xung đột.
- Ghi đề xuất việc ngoài phạm vi với `needs-triage`; không sửa lan.

## 5. Giữ quy tắc kỹ thuật
- Giữ backend dạng modular monolith: `router → service → repository`.
- Chỉ validate và gọi service ở router; đặt nghiệp vụ ở service, chỉ repository chạm DB.
- Cho module khác gọi qua service công khai; không đặt nghiệp vụ trong React component.
- Khóa dòng sự kiện bằng `SELECT … FOR UPDATE` cho mọi thay đổi sức chứa/đăng ký; đọc lại trạng thái sau khóa.
- Ghi thông báo trong cùng giao dịch; không cho NotificationService tự commit (PA3 ADR-002).
- Dùng Clock tiêm được và giờ server; hiển thị Asia/Ho_Chi_Minh, không gọi datetime.now() trực tiếp trong nghiệp vụ.
- Kiểm JWT, trạng thái tài khoản, MSSV, quyền và sở hữu ở backend trên mọi request cần bảo vệ; không tin UI (ADR-003).
- Viết type hints đầy đủ, giữ mypy strict sạch; dùng guard clause, tránh nhận/trả None, không nuốt exception.
- Giữ TypeScript strict; không dùng any nếu không ghi lý do.
- Dùng tiếng Anh cho tên, comment code, commit và UI theo PA3; dùng tiếng Việt cho tài liệu quy trình.
- Không hard-code secret/URL trong code; dùng biến môi trường, cập nhật .env.example khi thêm biến.
- Khi đổi schema, có Alembic upgrade/downgrade và kiểm trên PostgreSQL thật; không thay bằng SQLite.

## 6. Mở PR và nhờ review
- Làm đủ [workflow](docs/process/issue-workflow.md), dùng [PR template](.github/pull_request_template.md).
- Ghi Closes theo số GitHub, FR/UC, TC hoặc lý do chưa gắn, bảng AC và bằng chứng thật.
- Ghi rõ sai khác PA/slide, rủi ro và phần dùng AI.
- Điền checklist OWASP khi chạm xác thực, quyền hoặc SQL.
- Đợi CI trên commit mới nhất và ít nhất một người khác tác giả approve theo [review](docs/process/review.md).
- Chỉ tự rà hỗ trợ; không thay review của người hoặc nghiệm thu phase gate.

## 7. Kiểm chứng trước khi báo kết quả
- Chạy các lệnh chính thức ở [TESTING](docs/TESTING.md), đúng thư mục.
- Backend: ruff check ., ruff format --check ., mypy app, pytest.
- Frontend: npm run lint, npm run format:check, npm run typecheck, npm test, npm run build.
- Gốc repo: python -m unittest discover -s scripts/tests.
- Dùng DB test riêng; báo số pass/fail/skip và môi trường thực tế.
- Ghi rõ lệnh không chạy được và lý do; không đoán kết quả.
- Không bỏ qua, vô hiệu hóa, xóa hoặc nới test để làm CI xanh.
- Dừng và báo log/giả thuyết sau hai lần sửa test có chủ đích vẫn thất bại.
- Chỉ nói issue đạt Done khi có AC ↔ bằng chứng, kết quả lệnh, CI xanh, review của người, sai khác được xử lý và mục AI theo [DoD](docs/process/definition-of-ready-done.md).
- Không coi Draft PR, test skip hoặc thiếu CI là đã nghiệm thu.

## 8. Xử lý vướng mắc
- Dùng [blocker protocol](docs/process/blocker-protocol.md): thiếu thiết kế → needs-design-change; phụ thuộc/quyền → blocked.
- Ghi đang chờ gì, từ ai và bằng chứng; không tự đi vòng.
- Ghi lỗi ngoài phạm vi thành issue type:defect hoặc đề xuất nếu chưa được phép tạo.

## 9. Bàn giao
- Comment theo [handoff](docs/process/handoff.md), cập nhật STATUS trước khi kết thúc issue.
- Phân biệt đã triển khai, đã kiểm và còn chờ review/merge.
- Chỉ ghi Jira khi được người điều khiển yêu cầu; tôn trọng quyền đã giao, không hỏi lại vô ích.

## 10. Ghi AI-LOG
- Mỗi phiên có thay đổi, thêm entry theo [AI-LOG](docs/ai-usage/AI-LOG.md) trước commit cuối.
- Ghi công cụ/model, mục đích, file, bằng chứng, hạn chế và sai sót thật.
- Để phần thành viên kiểm tra cho người điền; không tự nhận người đã xác minh.
