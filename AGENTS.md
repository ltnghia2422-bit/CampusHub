# AGENTS.md — Quy tắc cho AI Coding Agents (Claude Code, Codex)

Đây là nguồn duy nhất của quy tắc. `CLAUDE.md` chỉ import file này. Quy trình chi tiết nằm ở `docs/process/`; không chép lại ở đây.

## 1. Dự án
CampusHub: web quản lý và đăng ký sự kiện miễn phí trong trường (MVP F01–F07). Quy trình **Waterfall** có phase gate; PA1–PA4 là **baseline đã đóng băng**. Stack: React 18 + Vite + TypeScript + Tailwind; FastAPI + Pydantic + SQLAlchemy + Alembic; PostgreSQL 15. Backend là modular monolith phân lớp (`router → service → repository`), module: `core, models, auth, events, registrations, notifications`.

## 2. Nguồn sự thật (khi mâu thuẫn, ưu tiên từ trên xuống)
1. PA2 (FR/NFR/BR/UC) → 2. PA3 (thiết kế, ADR, 16 bảng, SCR-01…14) → 3. PA4 (test case) → 4. nội dung GitHub issue → 5. code hiện có.

PA1–PA3 là PDF trong `docs/`. **Bản PA4 đã viết chưa có trong repo**: không tự đặt mã TC; cần tới thì hỏi.
Slide môn học là chuẩn phương pháp. Nếu việc cần làm khác PA hoặc slide: **dừng, nêu rõ chỗ khác, không tự chọn**.
Không sửa file `docs/PA*`; thay đổi baseline đi qua `docs/process/change-request.md`.

## 3. Trước khi bắt đầu một issue (đọc theo thứ tự)
`docs/STATUS.md` → issue được giao (AC, phụ thuộc, FR/UC) → FR/UC/BR/NFR liên quan trong PA2 → thiết kế liên quan trong PA3 → TC trong PA4 (nếu có) → `docs/ARCHITECTURE.md` → `AGENTS.md` trong thư mục sẽ sửa.
Mọi issue trong "Phụ thuộc" phải **đóng**; nếu chưa, dừng và báo. Mã UC lấy theo tiêu đề đặc tả PA2 §7, không theo `readme.md` của module.

## 4. Được làm / Không được làm
Được: sửa code và test trong phạm vi issue; đề xuất issue mới cho việc phát sinh; cập nhật `docs/STATUS.md`, `docs/ai-usage/AI-LOG.md`, `docs/traceability.md`.

Không được:
- mở rộng phạm vi ngoài AC của issue; làm F08–F11 hoặc email FR-44 (ngoài MVP);
- đổi quyết định kiến trúc (PA3 ADR) hoặc công nghệ; thêm thư viện mới mà chưa ghi lý do trong PR;
- sửa PA baseline, file `.env`, secret, cấu hình CI/bảo vệ nhánh khi issue không yêu cầu;
- push vào `main`, force-push, tự merge, tự duyệt PR của mình;
- tự đóng issue (trừ khi người giao việc yêu cầu rõ và đã có bằng chứng);
- bỏ qua, vô hiệu hóa hoặc xóa test để làm CI xanh;
- tuyên bố "xong" khi chưa có bằng chứng (mục 7).

## 5. Quy tắc kỹ thuật
- Ranh giới: router chỉ validate + gọi service; service chứa nghiệp vụ; chỉ repository chạm DB; module khác chỉ gọi qua service công khai. Không logic nghiệp vụ trong router hoặc component React.
- Mọi thay đổi sức chứa/đăng ký: khóa dòng sự kiện (`SELECT … FOR UPDATE`), đọc lại trạng thái sau khi khóa; thông báo ghi trong **cùng giao dịch**, NotificationService không tự commit (PA3 ADR-002).
- Thời gian: dùng `Clock` tiêm được, giờ server; hiển thị theo `Asia/Ho_Chi_Minh`; không gọi `datetime.now()` trực tiếp trong nghiệp vụ.
- Kiểm quyền ở backend ở **mọi** request (JWT, trạng thái tài khoản, MSSV, quyền Organizer/Admin, quyền sở hữu); không tin giao diện (PA3 ADR-003).
- Python: type hints đầy đủ, `mypy` strict phải sạch; guard clause; tránh trả/nhận `None`; không nuốt exception. TypeScript: `strict`, không `any` nếu không ghi lý do.
- Ngôn ngữ: tên, comment, commit và chữ trên giao diện bằng tiếng Anh (theo màn hình PA3); tài liệu quy trình bằng tiếng Việt.
- Không hard-code secret/URL; cấu hình qua biến môi trường; cập nhật `.env.example` khi thêm biến.
- Truy vết: PR ghi FR/UC; quy ước đặt tên test ở `docs/TESTING.md`.

## 6. Quy trình một issue (chi tiết: `docs/process/issue-workflow.md`)
Đọc → comment tóm tắt phạm vi → comment kế hoạch → **dừng chờ người duyệt nếu issue cỡ L hoặc chạm xác thực/đồng thời/giao dịch** → nhánh `feat|fix|test|docs|chore/CH-<số>-<mô-tả>` → code + test → kiểm chứng → tự rà → PR theo template → chờ CI + review của người khác → (người merge) → cập nhật STATUS/AI-LOG → comment bàn giao.
Một issue = một PR (ngoại lệ: Phase 0 gộp một PR). Việc phát sinh: tạo đề xuất issue (nhãn `needs-triage`).

## 7. Định nghĩa "xong" = có bằng chứng
Chỉ nói "xong" khi PR có: (a) bảng AC ↔ bằng chứng; (b) kết quả thật của các lệnh dưới; (c) CI xanh; (d) chỗ lệch PA (hoặc "không có"); (e) mục AI đã điền.

Lệnh kiểm chứng:
- Backend (`back-end/`): `ruff check .` · `ruff format --check .` · `mypy app` · `pytest`
- Frontend (`front-end/`): `npm run lint` · `npm run format:check` · `npm run typecheck` · `npm test` · `npm run build`
- Script và hook (gốc repo): `python -m unittest discover -s scripts/tests`

Không chạy được lệnh nào thì nói rõ lý do; **không** suy đoán kết quả.

## 8. Khi gặp vướng (chi tiết: `docs/process/blocker-protocol.md`)
- Mâu thuẫn hoặc thiếu trong yêu cầu/thiết kế: dừng, comment mục PA liên quan và các hướng giải quyết, gắn `needs-design-change`.
- Bị chặn bởi issue khác hoặc quyền: gắn `blocked`, ghi đang chờ gì từ ai.
- Test hỏng không sửa được sau 2 lần thử có chủ đích: dừng, báo log và giả thuyết; không đổi test cho khớp code.
- Lỗi ở chỗ khác: ghi issue `type:defect`, không sửa lan.

## 9. Bàn giao
Cuối mỗi issue một comment theo `docs/process/handoff.md`; cập nhật `docs/STATUS.md`.

## 10. AI-LOG
Mỗi phiên có thay đổi: thêm mục vào `docs/ai-usage/AI-LOG.md` theo mẫu trong file. Ghi trung thực kể cả khi AI sai. Người điều khiển Agent điền phần kiểm chứng và chịu trách nhiệm. Không đưa dữ liệu cá nhân hay bí mật vào công cụ AI.
