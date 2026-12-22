# AI Usage Log: CampusHub (nhật ký liên tục)

> **Vì sao có file này:** chính sách GenAI của môn bắt buộc mọi PA có AI Usage Log với các cột _Member · Tool · Task / purpose · How the output was verified and changed_. Dùng AI mà không khai báo bị xử lý như vi phạm liêm chính học thuật (slide 00; mục AI Usage Log trong PA1–PA5).
> File này ghi **mỗi phiên dùng AI**. Khi nộp PA, nhóm gom các entry của pha đó thành bảng AI Usage Log trong PA (mỗi dòng PA có thể gộp nhiều entry cùng mục đích).

## Quy tắc ghi

1. **Agent** thêm entry mới **ở đầu** mục "Nhật ký", trước khi kết thúc phiên và trước commit cuối. Mỗi phiên một entry; nếu một phiên làm nhiều issue thì mỗi issue một entry.
2. Agent điền các mục _Agent tự kiểm_. Mục **"Thành viên kiểm tra và chỉnh sửa"** do **người** điền khi review. Agent để trống, ghi `<chờ thành viên điền>`.
3. Ghi sự thật: test fail thì ghi fail; phần nào AI đề xuất bị người bỏ hoặc sửa thì ghi rõ.
4. Không dán secret, mật khẩu, dữ liệu cá nhân thật vào log.
5. Mọi điểm lệch PA hoặc slide ghi bằng dòng bắt đầu `⚠ LỆCH PA:` để dễ tìm khi viết PA5 "Deviations from the Design".

## Mẫu entry

```markdown
### AI-<số thứ tự> · <YYYY-MM-DD> · <ISSUE-KEY> · PA<4|5>

- **Thành viên:** <Họ tên> (người điều khiển Agent)
- **Công cụ / model:** <Claude Code (model…) | ChatGPT | Codex | Copilot | Gemini>
- **Mục đích:** <một câu, ví dụ: "Cài đặt UC-10 phần xác nhận ngay cho tài khoản có MSSV">
- **Truy vết:** UC-xx; FR-xx; BR-xx; AC-Fxx-y; CMP-xx; SCR-xx
- **Nhánh / PR:** `<branch>` / <link PR>
- **File chính thay đổi:** `<path>`, `<path>`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `pytest -q` → <n passed, m failed>; `ruff`/`mypy`/`eslint` → <kết quả>
  - AC đã có test: AC-Fxx-y (`test_...`), …
  - Chưa làm / còn hạn chế: <…>
- ⚠ LỆCH PA: <không có | mô tả + lựa chọn người dùng đã chọn>
- **Đề xuất issue mới:** <không có | …>
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền: đã review gì, sửa gì, bỏ gì, chạy lại test nào>
```

## Ví dụ đã điền

```markdown
### AI-007 · 2026-12-05 · SCRUM-51 · PA5

- **Thành viên:** Nguyễn Trường Sơn
- **Công cụ / model:** Claude Code
- **Mục đích:** Cài đặt RegistrationService.requestParticipation cho tài khoản có MSSV (xác nhận ngay, khóa dòng event).
- **Truy vết:** UC-10; FR-24, FR-25, FR-27; BR-06, BR-07; AC-F04-1, AC-F04-2, AC-F04-3; CMP-04; SD-01
- **Nhánh / PR:** `feat/SCRUM-51-register-event` / #23
- **File chính thay đổi:** `src/backend/app/registration/service.py`, `tests/registration/test_request_participation.py`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `pytest -q` → 48 passed; `ruff check .` → sạch; `mypy app` → sạch
  - AC đã có test: AC-F04-1 (`test_ac_f04_1_mssv_confirmed_immediately`), AC-F04-2 (`test_ac_f04_2_last_seat_concurrency`, 8 luồng), AC-F04-3
  - Chưa làm / còn hạn chế: nhánh Pending cho tài khoản không MSSV để lại cho SCRUM-52
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** thêm index (event_id, status) nếu đo NFR-01 chậm
- **Thành viên kiểm tra và chỉnh sửa:** Sơn đọc lại phần khóa; sửa thứ tự lấy `clock.now()` để nằm sau khi khóa (theo PA3 §3.4); chạy lại test đồng thời 3 lần, đều pass.
```

---

## Nhật ký

### AI-124 · 2026-12-22 · CH-903 (#264) · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ / model:** Codex (GPT-6)
- **Mục đích:** Rà soát J04 và phục hồi ảnh mặc định khi URL banner trả 404 tại SCR-04.
- **Truy vết:** UC-05, SCR-04, TC-105 (hiển thị ảnh), TC-98/100. Hợp đồng upload vẫn chờ chốt.
- **Nhánh / PR:** `fix/CH-903-banner-fallback` · PR #266
- **File chính thay đổi:** EventDetailPage.tsx và EventDetail.test.tsx.
- **Agent tự kiểm:** Test mới thất bại trước sửa. Sau sửa 143/143 test frontend đạt trên nền 19d56bb. Đã chỉnh định dạng hai file. Lint, format, build đạt. Ảnh JPEG hợp lệ tải được và URL trả 404 chuyển sang campus.svg ở cả sáu cấu hình. Không thử tải tệp lên máy chủ.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

<!-- Agent: thêm entry mới ngay dưới dòng này -->

### AI-128 · AI-CH904-SYNC-19D56BB · 2026-12-22 · CH-904 (#70, PR #252) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Xử lý hai review mới trên PR `#252` của Nhựt Anh (`#issuecomment-7937350951`) và Trường Sơn (`#issuecomment-7937427848`) sau khi PR `#261` (`UC-03`) và `#262` (`UC-15`) merge vào `main` (`19d56bb`, `22/12 10:25–10:26`).
- **Truy vết:** `origin/main` `19d56bb` (CI `50963160602` xanh 3/3); PR `#252`, `#261`, `#262`; `#70`
- **Nhánh / PR:** `docs/CH-904-fix-pa5-presentation-slides` / #252
- **File chính thay đổi:** `docs/presentation/CampusHub-PA1-PA5-Showcase.pptx`, `docs/management/reports/pa5-implementation-draft.md`, `docs/STATUS.md`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Gộp sạch `origin/main` (`19d56bb`) không xung đột.
  - Xác minh trực tiếp trên `19d56bb`: `/organizer/request` (`#261`), `NoticeForm` trong `Registrants.tsx` (`#262`); `56` file `front-end/src` (`44` TS/TSX), `5,456` TS/TSX LOC, `1,568` CSS LOC; `445` commit tổng (`202` merge + `243` non-merge, `228` conventional); `123` mục `AI-LOG.md` trên `main`; `cd front-end && npm test` → **`27 passed (27 files), 142 passed (142 tests)`**.
  - Cập nhật slide `4, 6, 7, 8, 11, 14, 15, 17, 18, 19, 20`, `chart5.xml`, `Microsoft_Excel_Sheet5.xlsx` và notes `1, 4, 6, 7, 8, 11, 14, 15, 18, 19`: ghi rõ **`23/23 UC implemented (PA4 RC acceptance pending)`**, giữ mốc đối chiếu `21/23` (`Dec 21`, `55c020f`, `+15 days`) vs `23/23` (`Dec 22 10:25–10:26`, `19d56bb`, `+16 days*`, chờ Lead chốt mốc), cập nhật `142/142 Vitest`, ghi mốc `74/89 PR` trước `#261/#262`.
  - Chưa làm / cần xác nhận: chưa chỉnh Google Docs PA5 mục `2.2` (không có quyền truy cập trực tiếp); chờ Lead (`@ltnghia2422-bit`) xác nhận cách tính mốc `21/12` vs `22/12`; `TC-07`/`TC-39` mới có kết quả của Nhựt Anh trên tree `68b5ebc`, chưa kiểm lại độc lập trên `main`; chưa mở trực tiếp bằng Microsoft PowerPoint desktop. Lưu ý: PR `#262` thêm mục `AI-122` ở cuối `AI-LOG.md` nên bị trùng số với `AI-122` trên nhánh PR `#252` (giữ nguyên để không phá tham chiếu cũ).
- ⚠ LỆCH PA: không có.
- **Đề xuất issue mới:** không có.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-123 · 2026-12-22 · CH-903 (#69) · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ / model:** Codex (GPT-6)
- **Mục đích:** Tái hiện và sửa lỗi tìm kiếm, xung đột gửi duyệt, giảm sức chứa và phản hồi trường bắt buộc.
- **Truy vết:** FR-10, FR-15, FR-16, FR-47 · UC-04/06/07/08/18 · TC-10/16/72/57
- **Nhánh / PR:** `fix/CH-903-event-boundaries` · #265
- **File chính thay đổi:** events/repository.py, events/service.py, EventEditor.tsx và các test liên quan.
- **Agent tự kiểm:** 5/17 kiểm tra lỗi trước sửa, 17/17 đạt sau sửa. Backend 1.024 đạt, 2 bỏ qua ở danh sách công khai. Frontend 146 đạt. Playwright phát hiện lỗi chọn fieldset khi bỏ trống. Đã sửa và kiểm tra lại 72 lượt trên SCR-09. CI đầu thiếu thông tin truy vết và nhật ký, đã bổ sung để chạy lại.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

⚠ LỆCH PA: TC-57 chặn ngay trên SCR-09 trước khi ghi. Kiểm tra mã 422 riêng qua API. Chưa nghiệm thu RC.

### AI-127 · AI-CH904-REVIEW-R3 · 2026-12-21 · CH-904 (#70, PR #252) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Rà soát lại toàn bộ review `TruongSn` (`#issuecomment-7915372892`) theo quy trình `receiving-code-review` và kiểm tra lịch sử `git` / `AI-LOG.md` của PR `#252`.
- **Truy vết:** PA1 p. 37 (`RE = P × L`, thang `10–90`); `origin/main` `3f40896` (`front-end/src/`); PR `#252`
- **Nhánh / PR:** `docs/CH-904-fix-pa5-presentation-slides` / #252
- **File chính thay đổi:** `docs/presentation/CampusHub-PA1-PA5-Showcase.pptx`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Xác minh lịch sử `AI-LOG.md`: `AI-001`–`AI-126` liên tục, không thiếu số, không xung đột (`AI-007` xuất hiện thêm một lần ở dòng mẫu đầu file); diff PR `#252` so với `origin/main` chỉ 4 file (`+177 -43`), `08a3932` là merge commit nên `git show --stat` hiển thị cả 43 file đổi tên/bổ sung từ `main` (`226e000`, `55c020f`); không force-push theo `AGENTS.md §4`.
  - Xác minh `git log --no-merges origin/main -- front-end/src/` cho Slide 5 (`Aleph` = `SCR-01/02/04/05/13/14`, `SCR-03` base, `N8` form; `AnhPham` = `SCR-03` filters, `SCR-06–12`, `F08`, `k6`, `E2E`).
  - Xác minh `PA1` PDF p. 40 (tr. 37): `Probability (10–90) × Loss (10–90)`, `max 8,100`; đối chiếu commit count `436` tổng = `199` merge + `237` non-merge (`222` conventional).
  - Áp dụng 6 chỉnh sửa XML trên Slide `5`, `8`, `12` và notes `7`, `12`; `validate.py` → **`All validations PASSED!`**; render LibreOffice PDF và kiểm tra PNG `5, 8, 12`: không tràn chữ, không chồng lấp.
  - Chưa làm / cần người xác nhận: chưa truy cập Google Docs PA5 (giờ công thực tế, phân công người nói); chưa chèn 2–3 ảnh chụp UI thật (cần quyết định thay đổi bố cục); chưa mở bằng Microsoft PowerPoint desktop; nhánh `main` cục bộ còn ở `bd07202` (sau `origin/main` 242 commit).
- ⚠ LỆCH PA: không có.
- **Đề xuất issue mới:** không có.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-126 · AI-CH904-UC-STATUS-FIX · 2026-12-21 · CH-904 (#70, PR #252) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Gộp `origin/main` (`3f40896`) vào PR `#252` (xử lý xung đột `AI-LOG.md` và đường dẫn `docs/presentation/`), sửa các góp ý còn lại của `TruongSn` trên `CampusHub-PA1-PA5-Showcase.pptx` (`#issuecomment-7915372892`), và cập nhật bảng trạng thái `F01–F12`, `UC-01–UC-23`, `SCR-01–SCR-14` sau PR `#253` trong `docs/management/reports/pa5-implementation-draft.md`.
- **Truy vết:** `main` code `55c020f` / docs `3f40896`; PR `#249`, `#250`, `#251`, `#252`, `#253`; issue `#70` (mở: PR `#261` chưa merge, `#259`)
- **Nhánh / PR:** `docs/CH-904-fix-pa5-presentation-slides` / #252
- **File chính thay đổi:** `docs/presentation/CampusHub-PA1-PA5-Showcase.pptx`, `docs/management/reports/pa5-implementation-draft.md`, `docs/STATUS.md`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Đối chiếu trực tiếp `front-end/src/App.tsx`, `Registrants.tsx`, `Attendance.tsx`, `Header.tsx`, `EventDetailPage.tsx` và `back-end/app/core/config.py` (`db_pool_size` default `5`) trên `origin/main` (`3f40896`).
  - Xác nhận số commit trên `origin/main`: `436` tổng cộng (`237` non-merge, `222` conventional); `121` mục `AI-LOG.md` trước khi gộp PR `#252`.
  - Áp dụng 26 chỉnh sửa XML + 1 chỉnh sửa embedded `Microsoft_Excel_Sheet8.xlsx` trên `docs/presentation/CampusHub-PA1-PA5-Showcase.pptx`: giảm phát biểu tuyệt đối (Slide 4, 13, 16, 17, 18), sửa Slide 12 ("kept unchanged" / "Auto-verified"), Slide 7 ("over one quarter (27%)", "non-merge commits"), Slide 16 ("Trial pool (15 conn)*" + ghi chú default `5`), Slide 17 ("initialized clients before race threads"), Slide 18 (`121 repo entries` trên `main 3f40896`), Slide 19/20 (phân biệt rõ **implemented `21/23`** vs **PA4 RC pending**, dự phòng API bước 02, 20–30s kết bài); xác minh toàn bộ `135` XML/rels parse sạch.
  - Cập nhật `docs/management/reports/pa5-implementation-draft.md` §2.2 tách rõ cột **Trạng thái triển khai** và **Nghiệm thu PA4**, thêm bảng `SCR-01`–`SCR-14`.
  - Kiểm chứng: `validate.py` (`C:\Users\trung\.agents\skills\pptx\scripts\office\validate.py`) → **`All validations PASSED!`**; `python -m unittest discover -s scripts/tests` → **`Ran 24 tests — OK`**; xuất PDF qua LibreOffice (`-env:UserInstallation` trong scratch) và kiểm tra trực quan PNG 10 slide đã sửa (`4, 7, 12, 13, 14, 16, 17, 18, 19, 20`): không tràn chữ, không chồng lấp, không cắt nhãn.
  - Chưa làm / còn hạn chế: chưa cập nhật các số liệu lịch sử ở §2.1/§2.3/§2.4 của bản nháp PA5 (`bd07202`); chưa mở trực tiếp bằng Microsoft PowerPoint desktop; chưa push lên remote (chờ người dùng xác nhận); PR `#261` (`UC-03`) và issue `#259` (`UC-15`) vẫn đang mở nên giữ `21/23`.
- ⚠ LỆCH PA: không có (không sửa baseline `docs/PA/PA*`).
- **Đề xuất issue mới:** không có (`#259`, `#260`/PR `#261` đã có sẵn).
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-125 · AI-CH904-SLIDES-SYNC · 2026-12-21 · CH-904 (#70) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini) + skills `pptx`, `data-storytelling`, `humanizer`
- **Mục đích:** Đồng bộ toàn bộ `CampusHub-PA1-PA5-Showcase.pptx` (bản tiếng Anh, 20 slide) theo `origin/main` mới nhất (`55c020f`) sau khi các PR `#246, #248, #249, #250, #251, #253` đã merge.
- **Truy vết:** `origin/main` `55c020f` (PR `#248` `CH-803`, `#249` `CH-304` SCR-11, `#250` `CH-305` SCR-12, `#251` `CH-703` SCR-10, `#253` integration); PA5 baseline `050c75c` / `05e6afe`; `#70`; PR `#252`
- **Nhánh / PR:** `docs/CH-904-fix-pa5-presentation-slides` / #252
- **File chính thay đổi:** `CampusHub-PA1-PA5-Showcase.pptx`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Cập nhật số liệu kiểm chứng trực tiếp từ `origin/main` (`55c020f`): **`14/14` màn hình PA3** (đã có `SCR-10`, `SCR-11`, `SCR-12`), **`21/23` full-stack UCs Done** (chỉ còn `UC-03` nút tự gửi yêu cầu Organizer và `UC-15` chuyển form N8 sang `SCR-10`), `5,330` TS/TSX LOC, `1,568` CSS LOC, `55` file `src`, `222/237` conventional commits, `119` mục `AI-LOG.md` trên `main`, cập nhật kịch bản Live Demo Slide 19 (bỏ điều kiện chờ PR `#253` cho `SCR-12`).
  - Quét chuỗi cũ (`19/23`, `11/14`, `d34f95a`, `4,794`, `177/191`, `PR #253 is open`, `115 repo`) → `0` kết quả sót.
  - Giữ trung thực baseline `89 member PRs` / `74/89 lacked formal review` (PA5 §2.3 GitHub review API snapshot) và `117 Vitest (050c75c) + 3 new UI test files` (chưa chạy lại `npm test` trên `55c020f`).
  - `python C:\Users\trung\.agents\skills\pptx\scripts\office\validate.py` → **`All validations PASSED!`** (`20 slides`, `217,543 bytes`).
  - Xuất PDF qua LibreOffice (`soffice.com`) và kiểm tra trực quan các slide đã đổi (`4, 5, 6, 7, 11, 14, 15, 17, 18, 19, 20`): không tràn chữ, không cắt nhãn (`23`, `21 | 2`, `14` trên Slide 14 đều sạch).
- ⚠ LỆCH PA: không có (không sửa baseline `docs/PA*`).
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-124 · AI-CH904-SLIDES-EN · 2026-12-21 · CH-904 (#70) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini) + skills `pptx`, `data-storytelling`, `humanizer`
- **Mục đích:** Chuyển toàn bộ `CampusHub-PA1-PA5-Showcase.pptx` (20 slide, biểu đồ, bảng, 5 named sections, speaker notes) sang tiếng Anh tự nhiên theo tiêu chí Delivery PA5 và `AGENTS.md` §5, giữ nguyên bố cục Stitch Design, mạch kể chuyện và số liệu đã rà soát ở PR #252.
- **Truy vết:** PA1 §1–§6 (WP 1.6.3); PA2 §4–§7; PA3 §3 & §5; PA4 §2–§5; PA5 `d34f95a` / `050c75c` / `05e6afe`; `#70`; PR #252
- **Nhánh / PR:** `docs/CH-904-fix-pa5-presentation-slides` / #252
- **File chính thay đổi:** `CampusHub-PA1-PA5-Showcase.pptx`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Quét ngôn ngữ trên toàn bộ slide, biểu đồ và speaker notes: `0` token tiếng Việt sót lại ngoài tên riêng 5 thành viên; 5 named sections đã chuyển sang tiếng Anh (`1. Story & Value` → `5. Lessons, Demo & Appendix`).
  - `python C:\Users\trung\.agents\skills\pptx\scripts\office\validate.py` → **`All validations PASSED!`** (`20 slides`, `217,207 bytes`).
  - Xuất PDF qua LibreOffice (`soffice.com`) và kiểm tra trực quan toàn bộ 20 trang: không tràn chữ, không va chạm shape, không cắt nhãn biểu đồ.
  - Chưa kiểm trực tiếp bằng Microsoft PowerPoint desktop.
- ⚠ LỆCH PA: không có (không sửa baseline `docs/PA*`).
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-123 · AI-CH904-SLIDES-REDESIGN · 2026-12-21 · CH-904 (#70) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini) + Stitch Design (project `3535451948040603249`) + skills `pptx`, `data-storytelling`, `humanizer`, `slide-decks`
- **Mục đích:** Thiết kế lại `CampusHub-PA1-PA5-Showcase.pptx` trên PR #252 để giảm mật độ kỹ thuật, kể chuyện rõ ràng hơn cho người nghe hỗn hợp (kỹ thuật & không chuyên) nhưng vẫn giữ đầy đủ số liệu chính xác, góp ý review `TruongSn`, và rubric `6 Project Presentation`.
- **Truy vết:** PA1 §1–§6 (WP 1.6.3); PA2 §4–§7; PA3 §3 & §5; PA4 §2–§5; PA5 `d34f95a` / `050c75c` / `05e6afe`; `#70`; PR #252
- **Nhánh / PR:** `docs/CH-904-fix-pa5-presentation-slides` / #252
- **File chính thay đổi:** `CampusHub-PA1-PA5-Showcase.pptx`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Thiết kế 8 slide mẫu (16:9, 1920×1080) trên Stitch Design (`https://stitch.google.com/projects/3535451948040603249`) bám bảng màu thật từ `front-end/src/index.css` (`#2054C7`, `#142541`, `#F5F8FD`, `#0D9488`, `#D97706`, `#BE123C`).
  - Sắp xếp lại mạch kể chuyện (`data-storytelling`: Vấn đề → Giải pháp → Đối tượng → Tổng quan → Đội ngũ/Phạm vi/Kế hoạch → Thiết kế → Kiểm chứng → Bài học/AI → Live Demo) và viết lại câu chữ tự nhiên (`humanizer`); chuyển commit hash, bảng công cụ phân tích tĩnh, migrations `0001–0008`, và chỉ mục SQL sang **Slide 20 (Phụ lục kỹ thuật Q&A)** và **Speaker Notes (20/20)**.
  - Giữ toàn bộ góp ý review PR #252 (4 UC Partial `UC-03/12/15/18`, `SCR-14 / UC-16`, `74/89 PR` chưa review hình thức, `Published ↗ Edit / ↘ Cancel`, `HTTP/JSON (chưa TLS)`, `117 Vitest (050c75c)`, tách `CH-803 CI 28/28` vs `PW local 42/42`, đơn vị cột AI-LOG, `4 bước lõi + 2 phụ`, điều kiện `PR #253` cho `SCR-12`, `≤ 10 phút Q&A`, kế hoạch dự phòng).
  - Kiểm chứng OOXML & thị giác: `python C:\Users\trung\.agents\skills\pptx\scripts\office\validate.py` → **`All validations PASSED!`** (`20 slides, 20 notes, 9 charts, 135 XML/rels, 5 named sections, 0 OOB`); xuất PDF qua LibreOffice (`soffice.com`) và kiểm tra trực quan toàn bộ 20 trang, sửa 5 lỗi nhỏ (xuống dòng Slide 1 & 3, va chạm pill giờ công Slide 5, khoảng cách cột phải Slide 6, nhãn `0` thừa biểu đồ Slide 14) rồi render & rà lại 5 slide đã sửa.
  - Chưa làm / cần thành viên kiểm tra: (1) chưa mở trực tiếp bằng Microsoft PowerPoint desktop; (2) chưa push/commit (chờ thành viên duyệt trước khi đẩy lên PR #252); (3) câu hỏi ngôn ngữ thuyết trình tiếng Anh / đồng bộ PR `#248/#249` & `#253` vẫn chờ nhóm quyết định.
- ⚠ LỆCH PA: không có (không sửa baseline `docs/PA*`).
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-122 · AI-CH904-SLIDES-FIX · 2026-12-21 · CH-904 (#70) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Sửa các lỗi review PR #246 và góp ý review của `TruongSn` trên PR #252 (`#issuecomment-7912839493`) trong `CampusHub-PA1-PA5-Showcase.pptx` (dữ liệu PA3 AI-log, trích dẫn PA1/PA2, đồng bộ PR #244/#245, sơ đồ Slide 9, số liệu review Slide 7, phân biệt CI vs local Playwright, lộ trình demo & speaker notes 15 phút, XML `<c:axId>`, sections, embedded `.xlsx`).
- **Truy vết:** PA1 §1–§5 (WP 1.6.3); PA2 §4–§7; PA3 p. 121–123 (`9 AI Usage Log`); PA5 `d34f95a` (PR #244, #245); `#70`; PR #246, #247, #252
- **Nhánh / PR:** `docs/CH-904-fix-pa5-presentation-slides` / #252
- **File chính thay đổi:** `CampusHub-PA1-PA5-Showcase.pptx`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Vòng 1 (`e291f2e`): sửa `chart10.xml` + `xlsx10` (PA3 AI Log `18 → 5`); đồng bộ `d34f95a` / PR #244–#245 (`chart5.xml` + `xlsx5`: `19/23` UCs, `11/14` màn hình, `4,794` LOC TS); sửa trích dẫn PA1/PA2 (Slide 2–8); xóa 9 `<c:axId val="2094734556"/>`; khôi phục 5 named sections; thêm speaker notes `19/19`; sửa thị giác Slide 4, 5, 6, 9, 14, 19.
  - Vòng 2 (theo góp ý `TruongSn` trên PR #252):
    - Slide 14: liệt kê đủ 4 UC Partial (`UC-03`, `UC-12`, `UC-15`, `UC-18`) trong hộp Partial; chuyển ghi chú `SCR-14 / UC-16 (#244)` sang hộp xanh.
    - Slide 7: sửa `64/89` → `74/89 PR chưa có review hình thức (64 không review lẫn cmt)` khớp biểu đồ Slide 15 (`3 + 12 = 15` formal).
    - Slide 3: bỏ ghi chú "cần đối chiếu 47 vs 39" khỏi slide, chuyển giải thích (`39` đến `#231`, `47` đến `21/12`) vào speaker notes.
    - Slide 6: ghi rõ Plan vs Actual (`+15 ngày`, `23/23 BE + CR`, giờ công thực tế chưa chốt trong repo — chờ đồng bộ PA5 Doc); cập nhật speaker notes phân bổ nháp 15 phút (mỗi người `≥ 2:00`).
    - Slide 9: vẽ lại nhánh `Published ↗ Edit → PublishedRevision` và `↘ Cancel → Cancelled` thay chuỗi tuyến tính gây hiểu nhầm.
    - Slide 10: đổi `HTTPS / JSON` → `HTTP / JSON (chưa TLS)` tránh mâu thuẫn Slide 17.
    - Slide 1, 2, 15, 16: ghi mốc `117 Vitest (050c75c)` và tách rõ `CH-803 CI (PR) 28/28` với `PW local 42/42`.
    - Slide 18: ghi rõ đơn vị cột ở chú thích biểu đồ AI-LOG (`PA1–PA4` PDF vs `PA5` tổng hợp).
    - Slide 19: ưu tiên 4 bước lõi (`Lõi`) + 2 bước phụ (`Phụ`), gắn điều kiện PR `#253` cho duyệt UI `SCR-12`, thêm phương án dự phòng vào slide & notes.
  - Vòng 3 (đối chiếu mục `6 Project Presentation`):
    - Slide 4: bổ sung câu Product Position Statement + đối tượng/thị trường (PA1 §2.2) ở phụ đề.
    - Slide 8: cập nhật 4 thẻ cân đối để thể hiện rõ `Use Case Model (23 UCs · 4 Actors)` + `Key NFRs (14 NFR · P01–P08)` + `D01–D03` + `D04–D07` (khớp PA2 pp. 29–30, 51–52).
    - Slide 19: bổ sung phạm vi chạy thật (`23/23 BE API · 19/23 UCs · 11/14 màn hình`) và nhãn `≤ 10 phút Q&A`.
    - Speaker notes: bổ sung câu chuyển tiếp (`[Chuyển tiếp → ...]`) trên Slide 1, 3, 4, 7, 9, 12, 17, 18.
  - OOXML & thị giác: `19 slides, 19 notes`, `116 XML/rels`, `0` dangling rels, `0` undeclared `axId`, 5 named sections; render LibreOffice PDF (`19` trang) và kiểm tra trực tiếp PNG các slide đã sửa (`1, 2, 3, 4, 6, 7, 8, 9, 10, 14, 15, 16, 18, 19`).
  - Chưa làm / chờ nhóm quyết định: (1) ngôn ngữ thuyết trình `English` theo tiêu chí Delivery PA5 — chưa dịch cả deck khi chưa xác nhận với giảng viên/nhóm; (2) tinh gọn mật độ chữ/vẽ lại Slide 8 (UC diagram) & Slide 12 (ERD); (3) chưa đồng bộ PR `#248/#249` (`9f8098b`) & `#253` đang mở vào số liệu chính; (4) chưa mở trực tiếp bằng Microsoft PowerPoint desktop / chưa xuất `docs/management/CampusHub-Final-Slides.pdf`.
- ⚠ LỆCH PA: không có (không sửa baseline `docs/PA*`).
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-121 · AI-CH904-SLIDES · 2026-12-21 · CH-904 (#70) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Tạo bộ slide tổng kết đồ án CampusHub (PA1–PA5, 19 slide) bằng `pptxgenjs` phục vụ thuyết trình cuối kỳ theo rubric PA1 WP 1.6.3.
- **Truy vết:** PA1 §1–§6 (WP 1.6.3); PA2 F01–F11, D01–D07; PA3 ADR-001..005, CMP-01..07; PA4 114 TCs; PA5 Google Doc (`050c75c`, 21/12/2026); `#70`
- **Nhánh / PR:** `docs/CH-904-pa5-presentation-slides` / #246
- **File chính thay đổi:** `CampusHub-PA1-PA5-Showcase.pptx`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - `validate.py CampusHub-PA1-PA5-Showcase.pptx` → `All validations PASSED!`
  - `slide_text.py` → đủ 19 slide, trích xuất sạch dữ liệu đối chiếu từ PA1–PA4 và PA5 Google Doc (`050c75c`).
  - Render PDF qua LibreOffice + PNG qua `pypdfium2` và kiểm tra thị giác từng slide: đã sửa nền tối Slide 1 & 19 (`HEX.navy`), ẩn nhãn `0` bị cắt ở biểu đồ chồng Slide 14, format số `0.0` cho giờ PERT Slide 6 và số nguyên cho PR/AI entries Slide 3 & 18, khoảng cách bullet & pill Slide 5/7/17.
  - Chưa làm / còn hạn chế: (1) chưa tải được 7 ảnh nhúng trong Google Doc PA5 do API trả `403 Forbidden` (file `.docx` trên Drive) nên slide dùng biểu đồ PowerPoint gốc và sơ đồ vector; (2) số liệu PA5 phản ánh snapshot Google Doc (`050c75c`), trước các PR merge sau đó (`#244`, `#245`); (3) % đóng góp PA5 Mục 1 trên Google Doc đang trống nên Slide 3 tách riêng PERT PA1 và số PR merge.
- ⚠ LỆCH PA: không có (không sửa tài liệu baseline `docs/PA*`).
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-125 · 2026-12-22 · CH-903 (#267) · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ / model:** Codex
- **Mục đích:** Làm rõ phản hồi sau khi hết phiên, tìm kiếm rỗng hoặc mất phản hồi đăng ký.
- **Truy vết:** PA2 NFR-11/12/13, PA3 SCR-01/03/04, PA4 J01–J03, TC-98/99/100.
- **Nhánh / PR:** fix/CH-903-session-feedback, liên kết qua #267.
- **File chính thay đổi:** client.ts, LoginPage.tsx, EventAgenda.tsx, RegistrationPanel.tsx và bốn tệp test.
- **Agent tự kiểm:** npm run lint, format:check, build và npm test đạt 148/148. Playwright với PostgreSQL riêng đạt 36/36 lượt. Chưa nghiệm thu thủ công trên RC.
- **Điều chỉnh sau CI:** Bổ sung nhãn FR/UC trong mô tả PR #268. TC-32 P1/P2 còn đối chiếu một phần câu cũ, đã đổi qa/ch803/browser.cjs sang so khớp toàn bộ câu mới, giữ đủ kiểm tra trạng thái và số lần ghi.
- **Lệch PA:** Không có. Giữ nguyên xử lý token và phân quyền.
- **Đề xuất issue mới:** Không có.
- **Thành viên kiểm tra và chỉnh sửa:** Chờ review.

### AI-120 · AI-CH504-CI · 2026-12-21 · CH-504 (PR #238) · PA5

- **Thành viên:** Lưu Trọng Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Sửa lỗi merge trong `front-end/tests/Discovery.test.tsx` (tách riêng `DiscoveryPage.test.tsx` và `Discovery.test.tsx`) và bổ sung `AI-LOG.md` để xanh CI trên PR #238.
- **Truy vết:** SCR-03, UC-04, CH-504, PR #238
- **Nhánh / PR:** `feat/CH-504-discovery` / PR #238
- **File chính thay đổi:** `front-end/tests/Discovery.test.tsx`, `front-end/tests/DiscoveryPage.test.tsx`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:** Xác minh qua CI GitHub Actions (`checks`, `frontend`, `backend`, `registration`, `CodeQL`).
- ⚠ LỆCH PA: không có
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-119 · AI-CH504-RETURN · 2026-12-21 · CH-504 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích và truy vết:** UC-04, UC-05, UC-13. Kiểm tra #243, chỉnh đích liên kết từ SCR-04 và SCR-06 về SCR-03. Không sửa API hoặc nhánh của Quân.
- **Tự kiểm:** 117/117 test frontend trên bản ghép, bấm quay về danh sách từ chi tiết và trang 404 trên Edge. Hai trạng thái SCR-06 kiểm tra bằng Vitest.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-118 · AI-CH703-DEC21 · 2026-12-21 · CH-703 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích và tự kiểm:** SCR-10, UC-12 · Danh sách người đăng ký, tìm theo tên đầy đủ hoặc MSSV chính xác, lọc, phân trang và số liệu tổng. Đã kiểm tra Vitest, Edge và ghép với #244 tại máy.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-117 · AI-CH305-DEC21 · 2026-12-21 · CH-305 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích và tự kiểm:** SCR-12, UC-18 · Duyệt hoặc từ chối sau xác nhận và ghi chú bắt buộc. So sánh phiên bản, tải lại khi xung đột. Đã kiểm tra Vitest và Edge trên bản ghép.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-116 · AI-CH304-DEC21 · 2026-12-21 · CH-304 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích và tự kiểm:** SCR-11, UC-18 · Hàng đợi, lọc trạng thái, phân biệt đề xuất mới và chỉnh sửa, phân trang, tải lại. Đã kiểm tra Vitest và Edge trên bản ghép.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-115 · AI-CH-406-UI · 2026-12-21 · CH-406 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích và truy vết:** UC-14, SCR-07, feat/CH-406-inbox, Inbox.tsx và Header.tsx. Thêm hộp thư cá nhân, số chưa đọc, liên kết sự kiện và đánh dấu đã đọc.
- **Tự kiểm:** Lint, build, format, typecheck và 106 test đạt. Kiểm tra thao tác ghi bằng mock. Chưa nghiệm thu RC.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-114 · AI-CH803-DEC21 · 2026-12-21 · CH-803 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích và tự kiểm:** UC-10, UC-11, UC-13 · Bổ sung kiểm tra giao diện SCR-06 sau SCR-04/05, phục vụ /registrations trong runner. Playwright 42/42 trên Chrome, Edge, Firefox ở 1366 và 360 px với PostgreSQL riêng. Kiểm tra 42 ảnh, 42 JSON và JUnit. Chưa chạy trên RC.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-113 · AI-CH504-UI · 2026-12-21 · CH-504 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích và truy vết:** SCR-03, UC-04, #110. Bộ lọc theo hợp đồng API Events trên main.
- **Nhánh và file:** feat/CH-504-discovery-filters, Discovery.tsx, discovery.css, EventAgenda.tsx, App.tsx, Campus.tsx và test.
- **Tự kiểm:** Vitest và Edge phát hiện trùng key giữa form và danh sách. Đã tách khóa, bổ sung kiểm tra số form. Định dạng lại CSS. Lint, typecheck, format, build và 93 test frontend đạt. Edge kiểm tra nhiều thẻ, gợi ý, lọc, quay lại, xóa lọc và trạng thái rỗng. Phân trang kiểm tra bằng dữ liệu mô phỏng.

### AI-112 · AI-CH-210-UI · 2026-12-21 · CH-210 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích và truy vết:** SCR-09, UC-06–08, feat/CH-210-event-form, EventEditor.tsx, events/router.py và service.py. Tạo và sửa sự kiện theo hai bước, chọn hoặc đề xuất thẻ, kiểm tra hạn đăng ký, xác nhận gửi duyệt tại dashboard và xác nhận thay đổi sự kiện đã công bố. GET /api/organizer/events/{event_id} đọc dữ liệu đầy đủ sau khi kiểm tra quyền Organizer và chủ sở hữu. Giữ nguyên endpoint công khai.
- **Tự kiểm:** 111/111 frontend trên nhánh form. Trên bản demo tích hợp cả SCR-07, 107/107 frontend, lint, typecheck, format, build và Ruff, mypy đạt. Sửa fixture dùng đúng chuỗi token. PostgreSQL vào recovery khi chạy toàn bộ backend, 850 đạt, 2 bỏ qua, 160 lỗi kết nối. Chạy lại 160/160 đạt. Edge và API demo đã tạo, đọc, sửa, gửi duyệt một sự kiện mới ở 360/768/1280. Không gửi email hoặc thực hiện duyệt thật trong kiểm thử UI. Chưa nghiệm thu RC.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-111 · AI-CH-209-UI · 2026-12-21 · CH-209 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích và truy vết:** SCR-08, UC-06–09, feat/CH-209-event-dashboard, OrganizerEvents.tsx. Dashboard Organizer, lọc trạng thái, quyền chỉ đọc, xác nhận gửi duyệt, hủy hoặc xóa nháp.
- **Tự kiểm:** 107 test frontend đạt, trong đó có kiểm tra thao tác qua mock. Chưa nghiệm thu RC.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-110 · AI-CH607-UI · 2026-12-21 · CH-607 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích và truy vết:** SCR-06, FR-36, UC-13. Kết nối giao diện lịch sử với hợp đồng F04/F05.
- **Nhánh và file:** feat/CH-607-registration-history, MyRegistrations.tsx, RegistrationPanel.tsx, RegistrationResultPage.tsx, App.tsx, Campus.tsx, index.css và test.
- **Tự kiểm:** lint, typecheck, format, build, 95 test frontend đạt. 5 test mới kiểm tra MSSV, lịch sử, phân trang, hủy/rút và chu kỳ cũ. Edge với API thật dừng ở giữ chỗ. Chưa thử ghi hủy trên dữ liệu demo.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-109 · AI-CH234-02 · 2026-12-21 · CH-234 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex, Playwright
- **Mục đích:** Cải tiến trang chủ theo vai trò, đồng bộ biểu mẫu, bảng và điều hướng, rà mức khớp với PA.
- **Truy vết:** PA2 trang 79–80, PA3 §6, PA4 NFR-13, SCR-01–14.
- **Nhánh:** feat/CH-234-campus-ui
- **File chính:** front-end/src/ui, events/EventAgenda.tsx, index.css, admin, registrations, todos và tests/EventAgenda.test.tsx.
- **Agent tự kiểm:** lint, format, typecheck, build và Vitest 90/90 đạt. Thêm 3 test về thời gian, phân trang, quyền, thử lại và dữ liệu trống. API từ chối hạn đăng ký dưới 24 giờ, đã chỉnh dữ liệu demo đúng quy tắc. Rà ảnh và sửa lệch chỉ số thống kê, phân trang, bảng và công tắc. Kiểm tra 152 lượt hiển thị trên ba trình duyệt với API thật. Kiểm tra chữ, focus và tràn ngang theo mẫu, không thay thế nghiệm thu hay thử toàn bộ hành vi PA4.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-108 · AI-CH234 · 2026-12-21 · CH-234 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ:** Codex
- **Mục đích:** Đồng bộ giao diện tiếng Anh trên các route hiện có và thay trang chủ tạm bằng điều hướng theo quyền.
- **Truy vết:** #234, PA3 §6, SCR-01/02/04/05, PA4 kiểm tra hiển thị và truy cập bàn phím.
- **Nhánh:** feat/CH-234-campus-ui
- **File chính:** front-end/src/index.css, ui/Campus.tsx, ui/Header.tsx, App.tsx, auth, events, registrations, admin, public và tests/Campus.test.tsx.
- **Agent tự kiểm:** npm ci, lint, typecheck, build và 87 test đạt, bao gồm 3 test mới về điều hướng. Prettier báo hai tệp quản trị, đã định dạng lại và kiểm tra đạt. Qua Edge phát hiện xung đột kiểu nút với công tắc và nhãn ẩn làm tràn bảng. Đã sửa CSS và giới hạn mô phỏng API đúng đường dẫn. Kiểm tra lại 42 tổ hợp trạng thái và kích thước, lấy mẫu focus, cỡ chữ và tương phản. Chưa kiểm tra mọi trạng thái lỗi, quyền quản trị và tổ chức dùng dữ liệu mô phỏng.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-107 · AI-FIX-218 · 2026-12-21 · #218 · PA5

- **Công cụ:** Codex
- **Yêu cầu và kết quả:** Chuyển tiếp /api từ Vite tới 127.0.0.1:8000 trong môi trường dev và bổ sung cách kiểm tra trong readme.
- **Truy vết:** UC-01, UC-04, UC-05, UC-10, UC-11, SCR-04/05
- **Nhánh:** fix/CH-218-vite-proxy
- **File chính:** front-end/vite.config.ts và readme.md
- **Agent tự kiểm:** npm ci, lint, format, typecheck, 84 test và build đạt. Edge qua Vite trả JSON cho /api/tags. Đăng nhập, đăng ký, F5 và hủy trả đủ 30 ghế. Trang gốc chỉ hiển thị tiêu đề. Chưa kiểm tra production.
- **Người kiểm chứng:** Chờ review.

### AI-106 · AI-CH804-TC88 · 2026-12-21 · CH-804 · PA5

- **Công cụ:** Codex
- **Yêu cầu:** Phân tích P95 và thử tái sử dụng kết nối mà không tăng trần mỗi worker.
- **Truy vết:** UC-04/05, NFR-01, TC-88, #69.
- **Nhánh:** perf/CH-804-tc88-pool
- **File:** app/core/config.py, app/core/database.py, tests/unit/test_database_pool.py trong back-end.
- **Tự kiểm:** 337 unit, 67 integration Events, Ruff, mypy đạt. k6 7.200 yêu cầu, A 10/12 và B 12/12 nhóm dưới 1 giây. Chưa có xác nhận P01. Chưa chứng minh pool là nguyên nhân duy nhất.
- **Người kiểm chứng:** Chờ review.

### AI-105 · AI-FIX-214 · 2026-12-21 · #214 · PA5

- **Công cụ:** Codex
- **Yêu cầu và kết quả:** Giới hạn fullName khi đăng ký ở 120 ký tự theo quyết định của Lead. Không thay đổi tên đã lưu.
- **Truy vết:** FR-01, UC-01, TC-01, NFR-07
- **Nhánh:** fix/CH-214-registration-name
- **File chính:** back-end/app/auth/schemas.py và back-end/tests/integration/test_register.py
- **Agent tự kiểm:** Trước sửa, 121 và 500 ký tự được chấp nhận. Sau sửa, API trả 422 và không tạo tài khoản. Tên Unicode 120 ký tự trả 201. Đạt 382 test unit và tích hợp đăng ký, Ruff và mypy.
- **Người kiểm chứng:** Chờ review.

### AI-104 · AI-CH-803-SCR05 · 2026-12-21 · CH-803 · PA5

- **Công cụ:** Codex
- **Yêu cầu và kết quả:** Playwright bấm nút đăng ký, xác nhận hủy/rút trên SCR-04 và kiểm tra trạng thái cùng số ghế trên SCR-05.
- **Truy vết:** UC-10, UC-11, FR-32, NFR-11, TC-32, #110, #224, #225
- **Nhánh:** test/CH-803-scr04-05-ui
- **File chính thay đổi:** qa/ch803/browser.cjs, qa/ch803/README.md
- **Agent tự kiểm:** 42/42 lượt trên Chrome, Edge và Firefox ở hai kích thước, gồm 12 lượt TC-32. Theo PA4 tr. 121, ca Hybrid còn mở. SCR-04 tự đọc lại sau lỗi và chưa có nút kiểm tra lại riêng. Lịch sử dùng API cho tới khi có SCR-06.
- **Người kiểm chứng:** Chờ review.

### AI-103 · AI-CH-407-SCR05 · 2026-12-21 · CH-407 · PA5

- **Công cụ:** Codex
- **Yêu cầu và kết quả:** SCR-05 chỉ dùng kết quả vừa ghi khi điều hướng PUSH. Khi tải lại hoặc quay lại, đọc trạng thái hiện tại từ máy chủ.
- **Truy vết:** FR-32, UC-10, UC-11, SCR-05, #225
- **Nhánh:** fix/CH-407-scr05-reload
- **File chính thay đổi:** front-end/src/registrations/RegistrationResultPage.tsx, front-end/tests/Registration.test.tsx
- **Agent tự kiểm:** Test hồi quy thất bại trước sửa. Sau sửa 84/84 Vitest, lint, format, typecheck và build đạt. Chromium với API mô phỏng đọc lại một lần khi F5 và hiển thị đúng trạng thái đã hủy. Chưa chạy trên RC.
- **Người kiểm chứng:** Chờ review.

### AI-102 · AI-CH-408 · 2026-12-21 · CH-408 SCR-10/14 thông báo · PA5

- **Thành viên:** Hoàng Anh Quân
- **Công cụ/model:** Claude (Sonnet 5.5), ChatGPT
- **Mục đích:** Triển khai chức năng gửi thông báo cho Organizer tại SCR-10 (đến người đăng ký sự kiện) và Admin tại SCR-14 (thông báo toàn hệ thống). Thêm form dùng chung, xem lại và xác nhận trước khi gửi, kiểm tra dữ liệu đầu vào, xử lý lỗi API và hiển thị số lượng người nhận.
- **Truy vết:** CH-408; SCR-10; SCR-14; UC-15, UC-16
- **Nhánh/PR:** feat/CH-408-notices
- **File chính thay đổi:** `front-end/src/notifications/NoticeForm.tsx`, `front-end/src/admin/NoticesTab.tsx`, `front-end/src/admin/AdminPage.tsx`, `front-end/src/registrations/Attendance.tsx`, `front-end/src/App.tsx` và các test liên quan.
- **Agent tự kiểm:** `npm test -- --run` → toàn bộ test suite pass. Có test cho form thông báo, validation, xử lý lỗi và idempotency. Sử dụng `Idempotency-Key` để hỗ trợ retry an toàn.
- ⚠ LỆCH PA: Không có.
- **Đề xuất issue mới:** Không.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-101 · AI-CH-504-fix · 2026-12-21 · CH-504 gỡ trang khám phá trùng · PA5

- **Thành viên:** Hoàng Anh Quân
- **Công cụ/model:** Claude (Sonnet 5.5)
- **Mục đích:** Gỡ `DiscoveryPage` do PR #238 thêm trùng với `Discovery` của PR #236 (cùng là SCR-03). Trên `main` route `/` bị khai báo hai lần nên `Home` bị che; sau thay đổi `/` trở lại `Home` và SCR-03 chỉ còn `Discovery` ở `/events`.
- **Truy vết:** CH-504; UC-04; SCR-03; PR #236, PR #238
- **Nhánh/PR:** fix/CH-504-remove-duplicate-discovery
- **File chính thay đổi:** `front-end/src/events/DiscoveryPage.tsx` (xóa), `front-end/tests/DiscoveryPage.test.tsx` (xóa), `front-end/src/App.tsx`, `front-end/tests/App.test.tsx`
- **Agent tự kiểm:** `npm run format`, `lint`, `typecheck`, `test` đều pass (17 file, 98 test). Không còn tham chiếu tới `DiscoveryPage` trong `src` và `tests`.
- **⚠ LỆCH PA:** Không có.
- **Đề xuất issue mới:** Không.
- **Thành viên kiểm tra và chỉnh sửa:** Đã chạy lại các lệnh trên máy cá nhân (Node v24.19.0).

### AI-100 · AI-CH803-211 · 2026-12-20 · CH-803 (#61) · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ / model:** Codex
- **Mục đích:** Kiểm tra SCR-04 và API đăng ký qua Playwright, thêm workflow PostgreSQL riêng.
- **Truy vết:** UC-10/11, FR-24, FR-27–30, FR-36–37, AC-F04-1/4/9, AC-F05-3, SCR-04.
- **Nhánh / PR:** test/CH-803-playwright-ci / [#211](https://github.com/ltnghia2422-bit/CampusHub/pull/211)
- **File chính thay đổi:** qa/ch803/browser.py, browser.cjs, .github/workflows/ch803.yml
- **Agent tự kiểm:** pytest browser.py đạt 24/24 Chromium và Firefox trước khi thêm kiểm tra DB trống, 36/36 Chrome, Edge và Firefox sau đó trên Windows. Ruff, Prettier và git diff --check đạt. PR ban đầu thiếu liên kết đóng issue, FR/UC và AI-LOG nên checks thất bại. Đã bổ sung.
- ⚠ LỆCH PA: Đăng nhập và chi tiết dùng UI. Ghi đăng ký và đọc lịch sử dùng fetch trong trang. TC-32 chỉ kiểm tra mất phản hồi đăng ký thành công. Chưa xác nhận E2E SCR-05/06.
- **Đề xuất issue mới:** Tiếp tục theo dõi giao diện ở #110.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-099 · AI-CH903-219 · 2026-12-20 · CH-903 TC-38 (#219) · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ / model:** Codex
- **Mục đích:** Chuẩn hóa bảy biến thể TC-38 thành kiểm thử hồi quy cho CI.
- **Truy vết:** FR-38, UC-17, AC-F06-1/6, BR-11, CMP-05.
- **Nhánh / PR:** test/CH-903-tc38-notification-recipients, #219.
- **File chính thay đổi:** back-end/tests/integration/test_notification_triggers.py
- **Agent tự kiểm:** pytest -W error trên PostgreSQL 15 đạt 7/7 khi chạy riêng và 130/130 khi ghép nhóm Admin, Notifications, Registrations, bao gồm 7 biến thể. Đã sửa lỗi độ dài dòng và kiểm tra lại Ruff. Đối chiếu dòng mới với hộp thư, gồm cả trường hợp N5 đi cùng N3 hoặc N7. Dùng seed_pair cho RejectedFull thay vì nhập helper từ bài đo P07.
- **Giới hạn:** TestClient và đồng hồ cố định, chưa xác nhận trên môi trường triển khai. Không thay đổi baseline.
- **Đề xuất issue mới:** Không.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-098 · AI-LOG-VERIFY-50 · 2026-12-20 · Agent kiểm chứng 50 entry AI-LOG của Sơn · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5); GitHub CLI
- **Mục đích:** Sơn đang ôn thi nên nhờ Agent kiểm chứng thay phần việc kiểm tra kỹ thuật cho toàn bộ entry chờ xác nhận, không điền thay Human Verification.
- **Nhánh / PR:** `docs/PA5-son-testing-governance` / PR #220
- **File chính thay đổi:** `docs/management/ai-log-son-verification-results.md`, `docs/management/ai-log-son-confirmation-list.md`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:** chạy lại `pytest -W error` (994 passed, 2 skipped), ruff, format, mypy, Alembic (số bảng 6/12/17 tại 0001/0002/0003, up/down/up/check), `scripts/tests` 24/24, frontend lint/typecheck/Vitest 74/build; đối chiếu commit, PR, comment GitHub và các khẳng định trong mã. Kết quả: 43 Verified, 7 Partially Verified, 0 Failed trên 50 entry ban đầu; AI-072 (tạo sau) được kiểm riêng, tính thêm 1 Verified: 44/7/0 trên 51 entry (sau đó AI-REVIEW-193 được nâng lên Verified khi CR #191 đóng: 45/6/0). Hồ sơ cũng ghi điều kiện còn thiếu của 7 entry Partially và các điểm lệch PA của AI-004/AI-005 chờ Lead; Agent không điền Human Verification (AGENTS.md §10).
- **Giới hạn:** không tái hiện được số test ở đúng commit lịch sử; không dựng lại từng mutation/review cũ; Partially: AI-004, AI-005 (cần quyết định của Sơn), AI-018, AI-048, AI-063, AI-067, AI-REVIEW-193 (cần môi trường hoặc Lead). Một số test tạm trên DB `campushub_verify` do Agent tạo và đã xóa.
- ⚠ LỆCH PA: không có thêm.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-097 · AI-PA5-TESTING-GOV · 2026-12-20 · Báo cáo Testing (PA4), Governance (PA1 WBS 1.6.2), kiểm tra README/proxy · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5); GitHub CLI
- **Mục đích:** Hoàn thiện trách nhiệm PA4 §2.8 (ENV-U/ENV-I) và PA1 WBS 1.6.2; kiểm tra khả năng tái lập môi trường theo README; đối chiếu #109 và trả lời #206.
- **Truy vết:** PA4 §2.2, §2.5, §2.8; PA1 WBS 1.6.2, §6.3; NFR-05/06/07
- **Nhánh / PR:** `docs/PA5-son-testing-governance` / PR mở sau commit này
- **File chính thay đổi:** `docs/management/pa4-unit-integration-report-son.md`, `docs/management/repo-governance-report-son.md`, `docs/management/pa5-implementation-draft.md` (D.2, D.8, D.11), `docs/STATUS.md`, `docs/management/ai-log-son-confirmation-list.md`
- **Agent tự kiểm:** `main` `2644085`, PostgreSQL 15.20: `pytest -W error --cov=app --cov-branch` 994 passed, 2 skipped, 94%; junit dùng để ánh xạ test sang mã TC theo tên (không phải đối chiếu expected result). README trên worktree sạch: migration (một head `0008_login_lockout`), seed (10 tag, 1 Admin, 1 MSSV), backend `/health` ok, CORS preflight đúng, nhưng `localhost:5173/api/tags` trả HTML nên frontend không nối được backend (#218). Số liệu governance từ `gh api` (quyền write, không admin).
- **Lỗi AI mắc:** (1) viết `rm -rf` cho một thư mục chưa tồn tại, hệ thống chặn, lệnh không chạy, người điều khiển ngắt; không có dữ liệu nào bị xóa; (2) comment #109 ghi sai "PA4 chưa có trong repo", đã đính chính tại #109; (3) lần đầu kết luận nhầm AI-004/AI-005 đã được điền xác nhận, đã sửa. Tạo worktree `D:/tmp_wt_repro` và DB `campushub_repro` (đã drop); worktree vẫn còn, chưa xóa vì chưa được phép.
- ⚠ LỆCH PA: có, ghi ở hai báo cáo: `main` chưa được bảo vệ (PA1 §6.3), phần lớn PR merge không có approval, 14 commit không Conventional Commits, PA4-DEMO-v1 chưa có, frontend thiếu proxy `/api`.

### AI-096 · AI-CH803-TC32 · 2026-12-20 · CH-803 TC-32 P1/P2 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ / model:** Codex
- **Mục đích:** Bổ sung hồi quy mất phản hồi khi hủy và chuẩn hóa trường hợp đăng ký trên runner Playwright.
- **Truy vết:** #61, FR-27, FR-29, FR-32, UC-10/11, AC-F04-9, SCR-04/05.
- **Nhánh / PR:** test/CH-803-tc32-recovery, #222.
- **File chính thay đổi:** qa/ch803/browser.py, browser.cjs và README.md
- **Agent tự kiểm:** Lần chạy cả bộ đạt 20 ca cũ rồi dừng ở P1 vì tên sự kiện mẫu không khớp lịch sử. Đặt tên rõ trong fixture, chạy lại riêng TC-32 với PostgreSQL 15 đạt 8/8 trên Chromium và Firefox ở hai kích thước. Kiểm tra một POST bị ngắt sau commit, dữ liệu khi tải lại, lịch sử và thông báo từng chu kỳ.
- ⚠ LỆCH PA: Kích hoạt ghi qua fetch trong trang, chưa kiểm tra nút thật và thông báo khôi phục. Giữ trạng thái Blocked cho TC-32 theo PA4.
- **Đề xuất issue mới:** Theo dõi UI ở #110.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-095 · AI-CH-802-FIXTURE-216 · 2026-12-20 · Sửa lỗi cô lập fixture ma trận RBAC (#216) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Xử lý phản hồi của Phạm Nhựt Anh tại PR #206: test `test_CH_802_no_secrets_or_other_users_data_in_responses` lỗi khi chạy riêng không có `JWT_SECRET`.
- **Truy vết:** NFR-03/10 (CH-802); lỗi cô lập test, không đổi nghiệp vụ
- **Nhánh / PR:** `test/CH-802-fixture-isolation-216` / PR mở sau commit này
- **File chính thay đổi:** `back-end/tests/integration/test_rbac_privacy_matrix.py` (override `get_password_hasher` trong `client_tokens`, `PasswordHasher(4)`)
- **Agent tự kiểm:** tái hiện trên `main` `2644085` (PostgreSQL 15, không đặt `JWT_SECRET`): `ValidationError jwt_secret`. Sau sửa, chạy riêng test đó và cả file 88 passed, 2 skipped, đều không đặt `JWT_SECRET`; toàn backend `pytest -W error` 994 passed, 2 skipped; ruff, format, mypy sạch. Không đổi assertion hay mã production. Cách sửa trùng đề xuất của Nhựt Anh và mẫu sẵn có ở `test_admin_accounts.py`.
- **Lỗi AI mắc:** dòng chú thích đầu quá 100 ký tự, ruff E501, đã rút gọn.
- ⚠ LỆCH PA: không có.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-094 · AI-PA5-SON-FINAL · 2026-12-20 · Bằng chứng cuối PA5 phần Sơn: E2E, audit AI-LOG, phụ lục D · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5), Playwright MCP cho E2E trình duyệt
- **Mục đích:** Chạy E2E Chromium cho F01-EXT (SCR-01) và F09-A (SCR-04, Study Corner) với backend và PostgreSQL thật; chạy lại toàn bộ lệnh kiểm chứng trên `main` `f94aeb9`; viết lại phụ lục D; audit AI-LOG; tạo danh sách entry chờ xác nhận.
- **Truy vết:** FR-04, BR-18, FR-57, FR-57.1; PA5 Mục 2
- **Nhánh / PR:** `docs/PA5-son-final-evidence` / PR mở sau commit này
- **File chính thay đổi:** `docs/management/pa5-implementation-draft.md`, `docs/traceability-extensions.md`, `docs/management/evidence/*`, `docs/management/ai-log-son-confirmation-list.md`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:** `main` `f94aeb9`, PostgreSQL 15: `pytest -W error` 971 passed, 2 skipped, coverage 94%; ruff, format, mypy sạch; frontend lint/format/typecheck/build sạch, Vitest 74/74, `npm audit` 0; `scripts/tests` 24/24; Alembic một head, upgrade/downgrade/upgrade/check sạch.
- **Lỗi AI mắc:** kịch bản E2E xóa nhầm cả hai mục To-Do (nút Delete đầu tiên) và một bước lọc theo học kỳ không chạy được vì kịch bản lỗi trước đó; đã ghi đúng giới hạn trong phụ lục D.4. Hết khóa 15 phút được mô phỏng bằng DB, không chờ thật. DB `campushub_e2e` và `campushub_mig` do Agent tạo và đã xóa; hai tiến trình uvicorn/Vite do Agent khởi động đã dừng.
- **Audit AI-LOG:** entry AI-062 của Sơn trùng mã với entry F12 của người khác, đã đổi thành AI-068; thêm dòng xác nhận còn thiếu cho AI-034, AI-041, AI-F09A-182, AI-064, AI-065, AI-068; không động vào entry của thành viên khác.
- **Bổ sung cuối ngày 20/12:** chạy E2E lọc To-Do theo học kỳ và năm học (đạt, ảnh `e2e-f09a-filter-semester-2.png`); chạy lại kiểm chứng trên nội dung `main` `2644085` (994 passed, 2 skipped, coverage 94%; Vitest 74/74; `scripts/tests` OK); mở issue #214 và #215 (`needs-triage`) cho hai phát hiện CH-807; sửa các đoạn STATUS lỗi thời; sửa nhầm lẫn ở danh sách xác nhận (AI-004/AI-005 chưa được điền, chỉ có điểm cần xác nhận). DB `campushub_e2e` tạo lại rồi xóa, uvicorn/Vite dừng.
- ⚠ LỆCH PA: ghi ở phụ lục D.5 (TC-80 P3d 403; nghiệm thu local; bảng và migration ngoài 16 bảng; lockout và To-Do ngoài MVP).
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-093 · AI-CH-807 · 2026-12-20 · CH-807 CORS và rà soát OWASP (#65, #67) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** `CORSMiddleware` đọc `CORS_ALLOW_ORIGINS` (không wildcard), test CORS và input safety, tài liệu bằng chứng OWASP.
- **Truy vết:** NFR-05, NFR-06, NFR-07; PA4 TC-92, TC-93, TC-94; PA3 §3.5
- **Nhánh / PR:** `feat/CH-807-cors-security-review` / PR của #65
- **File chính thay đổi:** `back-end/app/core/config.py`, `back-end/app/main.py`, `back-end/tests/unit/test_cors.py`, `back-end/tests/integration/test_input_safety.py`, `.env.example`, `docs/management/ch-807-security-review.md`
- **Agent tự kiểm:** PostgreSQL 15, gốc `main` `874f25b`: `pytest -W error` 985 passed, 2 skipped; ruff, format, mypy sạch; `scripts/tests` OK; `npm audit` 0; CodeQL 0 alert mở; quét bundle không thấy secret.
- **Lỗi AI mắc:** giả định `fullName` bị chặn khi quá dài (test đỏ 201); đã bỏ ca đó và ghi thành phát hiện vì PA không nêu giới hạn.
- **Chưa làm:** HTTPS/TLS (TC-93) vì không có cloud; không quét dependency Python; không kiểm log máy chủ thật.
- ⚠ LỆCH PA: nghiệm thu local thay vì cloud (Lead chốt ở #67); NFR-06 chưa kiểm chứng.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test. Entry này chỉ Partially Verified: điều kiện còn thiếu nêu trong mục "Điều kiện còn thiếu" của báo cáo đó; chưa được nâng lên Verified.

### AI-092 · AI-CH-181 · 2026-12-20 · F01-EXT Account Lockout (#181, CR #180) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Khóa đăng nhập 15 phút sau 5 lần sai mật khẩu liên tiếp theo kế hoạch Lead đã duyệt.
- **Truy vết:** FR-04, BR-18; AC-F01-3 (tùy chọn); UC-02 E2
- **Nhánh / PR:** `feat/CH-181-login-lockout` / PR mở sau commit này
- **File chính thay đổi:** `back-end/alembic/versions/0008_login_lockout.py`, `back-end/app/auth/{service,repository,router}.py`, `back-end/app/core/errors.py`, `back-end/app/models/identity.py`, `front-end/src/auth/LoginPage.tsx`, `front-end/src/api/client.ts`, test tương ứng
- **Quyết định tự chọn (Lead chưa trả lời 4 câu hỏi trong #181, dùng đề xuất):** HTTP **429** + `Retry-After` + `retryAfterSeconds`, mã `account_locked`; chấp nhận lộ sự tồn tại tài khoản khi bị khóa; không có Admin mở khóa sớm; tài khoản Disabled không bị đếm (hành vi F01/PA4 A10 giữ nguyên). Lần sai thứ 5 vẫn trả 401 `invalid_credentials`.
- **Migration:** `0008_login_lockout` (down_revision `0007_event_feedback_qa`) vì #200 đã merge trước; khác `0007` ghi trong comment của Lead. Cột `users.failed_login_attempts`, `users.locked_until`; model khai báo `deferred` và repository dùng Core + savepoint, nên F01 vẫn chạy khi chưa áp migration (test `test_extension_isolation` đạt).
- **Agent tự kiểm:** PostgreSQL 15: `pytest -W error` 883 passed (nhánh từ `main` `98bab92`, chưa gồm #206); ruff, format, mypy sạch; 9 test lockout (4/5 lần sai, 14:59 và 15:01, reset, đếm lại từ 1, 8 request đồng thời → 5×401 + 3×429, Disabled/email lạ, không lộ hash). Mutation bỏ `FOR UPDATE` → 1 test đỏ ở 3/3 lần chạy. Frontend: lint, format, typecheck, build sạch; Vitest 71/71.
- **Lỗi AI mắc và đã sửa:** lần đầu để cột lockout trong `User` làm vỡ test cô lập extension (đăng ký lỗi khi chưa có cột); `begin_nested()` của Session kích hoạt guard commit; tên constraint bị gắn tiền tố hai lần trong `downgrade`.
- **Chưa làm:** E2E trình duyệt; kiểm thử với `scripts` triển khai; rủi ro DoS tài khoản (kẻ biết email khóa nạn nhân 15 phút) cần ghi vào PA5.
- ⚠ LỆCH PA: không có (đúng PA2 FR-04/BR-18, tùy chọn); PA3 G-07 và PA4 B03 đang loại lockout nên cần CR #180.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-091 · AI-CH-182-SCR04 · 2026-12-20 · F09-A gắn SaveToTodoButton vào SCR-04 (#182) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Gắn nút vào `EventDetailPage` (SCR-04 đã có trên `main` qua #202) cho người đã đăng nhập, sự kiện Published.
- **Truy vết:** FR-57, FR-57.1; CR #180 (tính năng nâng cao ngoài MVP)
- **Nhánh / PR:** `feat/CH-182-save-to-todo-scr04` / PR mở sau commit này
- **File chính thay đổi:** `front-end/src/events/EventDetailPage.tsx`, `front-end/tests/EventDetail.test.tsx`, `front-end/src/todos/readme.md`
- **Agent tự kiểm:** `npm run lint`, `format:check`, `typecheck`, `build` sạch; Vitest 73/73 (3 test mới: ẩn khi chưa đăng nhập, gửi `relatedEventId` khi lưu, ẩn khi sự kiện Cancelled). Lần chạy đầu 1 test đỏ vì AI quên bước bấm "Add to list"; đã sửa test.
- **Chưa làm:** E2E trình duyệt với frontend + backend + DB thật cho SCR-04 chưa chạy trong phiên này (lần trước chỉ kiểm bằng trang thử tạm); Student không MSSV thấy nút nhưng backend trả 403 và nút hiện lỗi.
- ⚠ LỆCH PA: không có thêm so với mục D.6 (F09-A nằm ngoài PA3/PA4)
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-090 · AI-PA5-SON-UPDATE · 2026-12-20 · Cập nhật phụ lục D của Sơn cho PA5 (#17, #53, #60, #181, #182) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Cập nhật trạng thái các PR #206–#209 và Deviation TC-80 P3d (giữ 403 theo Lead) vào `docs/management/pa5-implementation-draft.md`. Chỉ tài liệu, không chạy test mới.
- **Truy vết:** PA5 Mục 2; #17, #53, #60, #181, #182
- ⚠ LỆCH PA: TC-80 P3d kỳ vọng 409, hệ thống trả 403 (Lead chốt ở #17)
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-089 · AI-CH-802 · 2026-12-20 · CH-802 Ma trận phân quyền và riêng tư (#60) · PA5

> Ghi chú 20/12: entry này ban đầu ghi nhầm là AI-062, trùng mã với entry F12-A/F12-B của thành viên khác; đã đổi sang AI-068. PR #206 và STATUS còn nhắc "AI-062".

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Viết test ma trận RBAC và riêng tư cho F01–F07 trên PostgreSQL thật (chỉ thêm test, không sửa mã sản xuất).
- **Truy vết:** NFR-03, NFR-10; PA3 ADR-003; PA4 cơ chế M9B (TC-06, TC-07)
- **Nhánh / PR:** `test/CH-802-rbac-privacy-matrix` / PR của #60
- **File chính thay đổi:** `back-end/tests/integration/test_rbac_privacy_matrix.py`
- **Agent tự kiểm:**
  - PostgreSQL 15 (cổng 5433), sau khi merge `origin/main` `98bab92`: `pytest -q -W error` → 962 passed, 2 skipped; `ruff check`, `ruff format --check`, `mypy app` (58 file) sạch.
  - Mutation: bỏ kiểm owner ở roster, bỏ kiểm Admin ở broadcast, bỏ lọc `user_id` của To-Do → test đỏ ở cả ba.
  - Lỗi AI mắc và đã sửa: lần đầu giả định sai (đăng ký cần MSSV; other_organizer dùng sự kiện của chính mình; seed participation thiếu `participation_changes` làm cancel lỗi); biến `text` che hàm SQLAlchemy.
  - Hạn chế: chưa có E2E trình duyệt; TC-87 (reuse token sau revoke) chỉ kiểm qua thay đổi quyền ở request kế; mã TC khác của M9B chưa gán.
- ⚠ LỆCH PA: không có. Hành vi ghi nhận: đăng ký sự kiện mở cho mọi tài khoản Active (không MSSV → PendingConfirmation); former Organizer đọc được sự kiện mình sở hữu (read-only); `/api/events`, `/api/tags` công khai bỏ qua Authorization.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-088 · AI-CH-604 · 2026-12-20 · CH-604 nghiệm thu Scheduler (#53) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Chạy lại và ghi bằng chứng nghiệm thu theo hướng Lead chốt ở #53; không viết mã mới.
- **Truy vết:** FR-26; NFR-03; ADR-005; PA4 B06, TC-115
- **Nhánh / PR:** `docs/CH-604-acceptance-evidence` / PR của #53
- **File chính thay đổi:** `docs/STATUS.md`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:** `scripts/tests` 24/24; 11 test release/idempotency passed (PostgreSQL 15, `-W error`). Không chạy workflow thật: chưa có `API_BASE_URL`, `SCHEDULER_SECRET`.
- ⚠ LỆCH PA: không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test. Entry này chỉ Partially Verified: điều kiện còn thiếu nêu trong mục "Điều kiện còn thiếu" của báo cáo đó; chưa được nâng lên Verified.

### AI-087 · 2026-12-20 · F12-A & F12-B Event Feedback & Q&A (#153) · PA5

- **Thành viên:** Lưu Trọng Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Triển khai mở rộng sau MVP Mục #5 F12-A (Event Feedback — `FR-64`, `FR-64.1`) và Mục #6 F12-B (Event Q&A — `FR-65`, `FR-65.1`).
- **Truy vết:** FR-64, FR-64.1, FR-65, FR-65.1, NFR-07, ADR-002, ADR-003; `#153`
- **Nhánh / PR:** `feat/CH-f12-event-feedback-qa` / PR #200
- **File chính thay đổi:** `back-end/app/models/feedback_qa.py`, `back-end/app/models/__init__.py`, `back-end/alembic/versions/0006_event_feedback_qa.py`, `back-end/app/events/{feedback_qa_schemas,feedback_qa,feedback_qa_router}.py`, `back-end/app/main.py`, `back-end/tests/unit/test_feedback_qa.py`, `back-end/app/events/AI_Usage.md`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `py_compile` đạt; `ruff check`, `ruff format --check`, `mypy app`, `pytest` xác minh trên CI GitHub Actions PostgreSQL 15 của PR #200.
  - Chưa làm / còn hạn chế: phần giao diện Frontend (SCR-04/SCR-08) và integration test PostgreSQL tách theo dõi riêng.
- ⚠ LỆCH PA: Tính năng mở rộng Could-Have sau MVP theo `docs/Additional/Tính năng nâng cao.pdf` (Mục #5, #6); migration cộng thêm `0006_event_feedback_qa`, cô lập hoàn toàn với MVP F01–F07.
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-086 · AI-F09A-REBASE-182 · 2026-12-20 · Sửa nhánh F09-A sau khi Lead merge `main` vào (#183, #182) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Lead merge `main` vào `feat/CH-182-student-todos` (`e1c931d`, 08:54Z) và chuyển PR #183 sang "Ready for review". Nhánh lúc đó đỏ và có hai Alembic head. Chỉ sửa cơ học, không thêm nghiệp vụ.
- **Phát hiện:** (1) CI `backend` fail ở `ruff check`: `app/main.py` import trùng `FastAPI` (kết quả gộp `APIRouter, FastAPI` của tôi và `Depends, FastAPI` của #193). (2) Hai head: `0005_email_notifications` (đã vào `main` qua #193) và `0005_student_todos`, cùng `down_revision = 0004_attendance`; CI chưa tới bước test nên chưa báo.
- **Chỉnh sửa:** `ruff --fix` cho `main.py`; đổi `0005_student_todos` thành `0006_student_todos`, `down_revision = 0005_email_notifications`; ca `test_extension_isolation` hạ xuống `0005_email_notifications` thay vì `0004_attendance`; cập nhật đoạn migration trong STATUS. Không đổi logic To-Do.
- **Cách kiểm chứng (worktree riêng trên ổ D:, ở nhánh sau khi sửa, PostgreSQL 15.20):** `alembic heads` một head (`0006_student_todos`); `pytest tests -W error` **787 passed**; ruff, format, mypy sạch. Frontend (`npm ci`): typecheck, lint, format:check, build đạt, **47/47 Vitest** (9 file). Số này là trên **nhánh F09-A đã gộp `main`**, không phải `main`.
- **Không khẳng định:** CR #180 **chưa được Lead duyệt** (không có phản hồi nào của Lead trên #180/#181); PR không nên merge cho tới khi CR được duyệt. Việc chuyển sang Ready for review do Lead thực hiện; không rõ ý định, đã hỏi ở comment PR. Nút Save chưa gắn vào `EventDetailPage.tsx` (CR chưa duyệt; Events vẫn 501 và lệch camelCase/snake_case).
- **Evidence:** PR #183, commit sau đây của nhánh, issue #182, CR #180.
- ⚠ LỆCH PA: không có thêm.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-085 · AI-SYNC-20-12-C · 2026-12-20 · Đồng bộ main `6384208`, xung đột #183, điểm tích hợp SCR-04, thứ tự migration · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Sau khi #189, #190, #195, #196 merge: đồng bộ, kiểm xung đột #183, kiểm điểm gắn `SaveToTodoButton`, kiểm blocker và thứ tự migration. Không viết code mới (F09-A chờ CR #180, lockout chờ duyệt kế hoạch #181).
- **Kết quả / cách kiểm chứng:** `git merge-tree --write-tree` giữa `feat/CH-182-student-todos` (`f4d2506`) và `main` (`6384208`): xung đột chỉ ở `docs/STATUS.md` và `front-end/src/App.tsx`; `AI-LOG.md` tự gộp. Phương án: merge `main` vào nhánh của tôi (không force-push), giữ cả hai tuyến `/student/todos` và `/events/:eventId` và cả hai phía STATUS. Chưa thực hiện vì chờ CR. `EventDetailPage.tsx` trên `main` có `event.id` (number), `event.title`, `event.status` khớp props `SaveToTodoButton`; vị trí gắn là dưới `<p>{event.description}</p>`, chỉ khi `status === 'Published'`. Blocker đọc từ mã: `get_event_service`, `get_tag_service`, `get_current_user` vẫn 501; `EventDetailResponse` là snake_case không alias, trong khi `types.ts` của SCR-04 là camelCase (đã báo ở #110). Migration: `main` chỉ có `0004_attendance`; #193 (`0005_email_notifications`) và #183 (`0005_student_todos`) cùng giữ `0005` (đã đề xuất quy ước ở #193). #187 (`2afc2d4`) và #193 (`e83b220`) chỉ có merge `main` và một commit docs, nên không review lại nội dung; CI backend của hai PR đang chạy lúc kiểm.
- **Lỗi / thiếu sót phát hiện:** lần thử merge bằng worktree thất bại vì ổ C: đầy 100% (`No space left on device`, 0 byte trống; thư mục scratchpad chỉ 1,8 MB); đã dọn worktree hỏng, chuyển sang `merge-tree` (chỉ ghi vào `.git` trên ổ D:). Việc giải phóng ổ C: cần người dùng quyết định, tôi không xóa gì ngoài thư mục tạm của tôi. `.git/worktrees/wt-main` không xóa được (Permission denied), có từ trước.
- **Evidence:** `main` `6384208`; PR #183 (`f4d2506`, draft), #187, #190, #193, #196; comment trên #110 và #193. Đây là kiểm tra đọc mã và `merge-tree`, không có kết quả test mới.
- **Chưa làm:** #60, #65, #53, #157, #180, #181, #191 chưa có phản hồi mới của Lead.
- ⚠ LỆCH PA: không có thêm.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-084 · AI-REVIEW-193 · 2026-12-20 · Review PR #193 (F06-EXT email, #192, CR #191) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Review PR của Trung Nghĩa theo yêu cầu chính thức: migration, phân quyền preferences, secret, giao dịch (`after_commit`/`after_rollback`), idempotency, timeout, tác động lên F01/MVP và F09-A/F01-EXT.
- **Kết quả AI tạo ra:** một comment review trên #193 ở `e0ab4ae`, chưa approve chính thức.
- **Cách kiểm chứng:** **worktree riêng** ở đúng `e0ab4ae` (dựa trên `main` bd07202), PostgreSQL 15.20: `pytest tests -W error` 723 đạt, 3 lỗi; ruff, format, mypy sạch; unit mới 9/9 đạt; ca migration đạt. Đối chiếu log CI run `50599940848` (backend đỏ vì cùng 3 lỗi). Đọc `email.py`, `service.py`, `repository.py`, router, migration. Kiểm tra `EmailMessage` từ chối `\n` trong header.
- **Lỗi / thiếu sót phát hiện:** lần fail CI đầu (`792a433`, trùng tên file) đã được sửa ở `e0ab4ae`, nhưng 3/4 ca tích hợp gọi sai helper (`account()` nhận email vị trí, cờ `organizer`/`admin`, `before_start`), nên các tiêu chí rollback, timeout, opt-out, idempotency chưa có bằng chứng chạy trên PostgreSQL. Khi vá tạm trong worktree (không commit, đã xóa) tôi gặp thêm lỗi chữ ký `before_start` nên dừng. Gửi đồng bộ trong hook khi không có `BackgroundTasks` (scheduler); N9 tuần tự không giới hạn; dependency toàn cục trên mọi route.
- **Chỉnh sửa thực tế:** không sửa nhánh của Trung Nghĩa; chỉ comment.
- **Evidence:** PR #193 (`e0ab4ae`), issue #192, CR #191, comment #192 về thứ tự migration. Số liệu 723/3 là trên worktree riêng, không phải `main`.
- **Chưa kiểm:** gửi thật qua SMTP/Resend; frontend `EmailPreferences` (CI xanh, không chạy lại); không đối chiếu mã TC PA4 (FR-44 không có TC).
- **Cập nhật (HEAD `0da553c`):** Trung Nghĩa sửa helper trong test (`469caa0`, `5961dbc`), mã sản phẩm không đổi; CI xanh. Worktree riêng ở `0da553c`: `pytest tests -W error` 726 đạt (713 + 13), ruff và mypy sạch, 4 ca tích hợp đạt. Đột biến tạm (đã hoàn nguyên): bỏ `after_rollback`, gửi trước commit, gửi cho mọi người nhận, bỏ opt-out đều làm test fail; đột biến `except KeyError` cho `2 errors` khi nạp nên **không kết luận được**. Đo trực tiếp: `commit()` không có `BackgroundTasks` mất 3,0 s với 3 người nhận (gửi đồng bộ trong hook) nên đường scheduler không bất đồng bộ; đã nêu trong review bổ sung. Đọc #194/PR #195 (bản nháp PA5 Mục 2 của Trung Nghĩa) để không viết trùng; không có phần nào tôi viết lại.
- ⚠ LỆCH PA: FR-44 là Could và bị loại khỏi MVP (D07); chờ CR #191.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-083 · AI-F01EXT-PLAN-181 · 2026-12-20 · Kế hoạch F01-EXT Optional Lockout, CR #180, phân công #153 · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Đăng ký hai tính năng nâng cao #3 F09-A và #4 F01-EXT trên #153, lập change request và kế hoạch kỹ thuật cho lockout (BR-18, AC-F01-3). Lockout chạm xác thực và giao dịch nên theo AGENTS §6 chỉ đăng kế hoạch, không viết code.
- **Kết quả AI tạo ra:** issue #180 (CR: F09-A và F01-EXT ngoài MVP), #181 (kế hoạch lockout: hai cột trên `users`, mốc khóa, quyết định còn mở), #182 (F09-A); ghi chú thứ tự migration (`0006_login_lockout` sau `0005_student_todos` nếu F09-A merge trước).
- **Cách kiểm chứng:** đọc `docs/Additional/Tính năng nâng cao.pdf`, `CampusHub_Tasks.docx`, PA2, PA3, PA4 (bản trích văn bản của PA nằm ngoài repo); kiểm `alembic heads` (một head `0004_attendance` trên `main`).
- **Lỗi / thiếu sót phát hiện:** PA2 dừng ở FR-62 nên FR-63/FR-63.1 không có trong PA2 gốc (chỉ trong tài liệu nâng cao v2); PA3 G-07 chỉ thêm cột lockout nếu PA4 chọn, và PA4 B03 loại lockout; PA3 chưa có bảng `student_todos`. Bốn câu hỏi chưa chốt: chính sách chống khóa tài khoản người khác (DoS), rò tồn tại tài khoản qua `account_locked`, 423 hay 429, mở khóa bởi Admin.
- **Chỉnh sửa thực tế:** kế hoạch ban đầu dự kiến `0005_login_lockout`; sau khi F09-A chiếm `0005` tôi bổ sung comment ở #181 (không sửa phần mô tả) và thêm test `test_migration_heads.py` để bắt trường hợp hai head.
- **Evidence:** issue #180, #181, #182, comment trên #153, #60, #65, #53. Trung Nghĩa ủng hộ Phương án 1 ở #180 (07:36Z) và đề nghị truy vết theo FR-57 và FR-04/BR-18, còn tôi ghi cả hai nguồn ở `docs/traceability-extensions.md`; **chưa có quyết định của Lead**, CR chưa được duyệt.
- **Chưa làm:** không có code lockout, không có cột DB, không có thay đổi SCR-01, không có test mốc 4/5 lần sai, 14:59 và 15:01; chờ duyệt.
- **Phối hợp migration (20/12):** Trung Nghĩa đăng ký F06-EXT (#192, CR #191) dự kiến `0005_email_notifications`; đã đề xuất ở #192: PR merge trước giữ số, PR sau đổi số và `down_revision`; `test_migration_heads.py` (PR #183) bắt hai head. Chưa có phản hồi; không làm thay F06-EXT.
- ⚠ LỆCH PA: FR-63/FR-63.1 không thuộc PA2 gốc; lockout bị PA4 B03 loại. Đã nêu trong CR #180.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-082 · AI-REVIEW-184 · 2026-12-20 · Review PR #184 (ổn định test hai Admin đồng thời, #177) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Kiểm tra PR của Nhựt Anh sửa ca flaky `test_decide_review_concurrent_dual_admin_allows_only_one_decision` dưới `-W error` (issue #177 tôi mở).
- **Kết quả AI tạo ra:** comment review trên #184 (`fca57c2`), chưa approve chính thức.
- **Cách kiểm chứng:** worktree riêng ở đúng HEAD, PostgreSQL 15.20: `-k dual_admin -W error` **0/20 lần fail**; trên `main` trước đó fail 2/12 với `-W error` và 0/12 không cờ. Cả file `test_admin_reviews.py` 12 đạt. Oracle `[200, 409]`, version 2, đúng một N5 và một N7 giữ nguyên; không đổi mã sản phẩm.
- **Lỗi / thiếu sót phát hiện:** nguyên nhân gốc (cảnh báo pydantic `UnsupportedFieldAttributeWarning`) chưa tìm ra, PR chỉ né; đề nghị không coi #177 đã giải quyết gốc. Cả #176 và #173 cùng sửa cuối STATUS và AI-LOG nên sẽ xung đột khi merge.
- **Chỉnh sửa thực tế:** không sửa mã của PR; chỉ comment. Sau đó Trung Nghĩa xác nhận không lỗi phải sửa.
- **Evidence:** PR #184 `fca57c2`; issue #177.
- ⚠ LỆCH PA: không có.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-081 · AI-MUTATION-20-12 · 2026-12-20 · Mutation testing khi review #173, #176, #189 · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Kiểm tra test có oracle thật (có phát hiện lỗi) thay vì chỉ đạt; sửa tạm mã sản phẩm trong worktree riêng và hoàn nguyên sau mỗi lần.
- **Kết quả AI tạo ra:** (#173) bỏ `with_for_update` ở `lock_event` làm `test_TC_71_TC_89_capacity` fail; đảo FIFO làm 4/4 ca `test_TC_26_63_115` fail. (#176) `rollback → commit` ở `core/store.py` làm `test_TC_95_C[rollback]` fail. (#189) 8 đột biến trên `registrations/repository.py`: 7 bị unit mới bắt (FOR SHARE→UPDATE, bỏ tie-break `id` của FIFO, đảo thứ tự roster, bỏ nhánh `offset >= total`, `cycle_no += 2`, `==`→`LIKE`; bỏ `ORDER BY change_no` thì unit không bắt nhưng integration bắt 1 ca); đảo thứ tự lịch sử `changed_at`/`id` **sống sót cả 740 test**.
- **Cách kiểm chứng:** sau mỗi lần `cp` bản gốc về và `cmp` xác nhận worktree sạch; worktree xóa sau khi xong.
- **Lỗi / thiếu sót phát hiện:** khoảng trống oracle ở thứ tự lịch sử My Registrations (ghi là gợi ý ở #189, chưa rõ PA có quy định). Lần review đầu #173 của tôi bỏ sót vòng đời `_engine` (Trung Nghĩa nêu, tôi đã xác nhận bằng đọc mã, không bằng đột biến).
- **Chỉnh sửa thực tế:** không có thay đổi mã nào được commit từ các đột biến.
- **Evidence:** comment trên #173, #176, #189.
- ⚠ LỆCH PA: không có.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-080 · AI-ENV-DEPS-20-12 · 2026-12-20 · Môi trường thử, dependency và blocker (CH-604, CH-802, CH-807, #17, #67) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Chuẩn bị môi trường kiểm thử cục bộ và rà dependency/blocker của các việc bắt buộc. Phần review #173/#176 ngày 20/12 nằm ở `AI-SYNC-20-12` (PR #178, nhánh `docs/CH-604-review-sync-20-12`); không lặp lại ở đây.
- **Kết quả AI tạo ra:** bật Docker Desktop và container PostgreSQL cổng 5433 (DB `campushub_test`); DB tạm `campushub_e2e` cho Playwright (đã xóa); xác minh `release-tick.yml` chỉ có `workflow_dispatch` với `dry_run=true`, `schedule` đang comment, chưa có lần chạy, repo chưa có biến `API_BASE_URL` và secret `SCHEDULER_SECRET`; xác minh CH-303 (#42) đã đóng nên CH-802 hết chặn dependency, nhưng router sự kiện trên `main` vẫn trả 501 và kế hoạch CH-802 giai đoạn 1 chưa được Lead duyệt.
- **Cách kiểm chứng:** `origin/main` ở `bd07202`; `alembic heads` một head; `git ls-tree` trên toàn bộ nhánh remote cho thấy không có `EventDetail*` (SCR-04); `gh` đọc trạng thái issue/PR.
- **Lỗi / thiếu sót phát hiện:** Docker tắt lúc đầu; ca flaky dưới `-W error` (#177); `tmp_path` mặc định lỗi quyền nên phải dùng `--basetemp`; cấu hình tạm của backend lần đầu sai (`BCRYPT_ROUNDS`, `JWT_LIFETIME_MINUTES` ngoài giới hạn). Không có `TRACKING.md` trong repo nên chưa cập nhật tệp đó.
- **Chỉnh sửa thực tế:** thêm đề xuất đóng #157 ở #53 (để Lead quyết, #53 vẫn mở); không bật cron, không gọi production.
- **Evidence:** issue #53, #60, #65, #157, #177, #179; PR #178.
- **Chưa làm / đang chờ:** CH-802 (#60), CH-807 (#65), CH-604 (#53, #157) chờ Lead; #17 và #67 đã đóng.
- ⚠ LỆCH PA: không có.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-079 · AI-REVIEW-189-186-173 · 2026-12-20 · Review #189, kiểm lại #186, bổ sung #173, phản hồi CR #180

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Review #189 (`409b90c`, 27 unit test dữ liệu/HTTP F04/F05) theo yêu cầu của Nhựt Anh; xác nhận delta `f8043b2` của #186; đối chiếu mục "phải sửa" của Trung Nghĩa ở #173.
- **Agent tự kiểm:** worktree riêng ở đúng `409b90c`, PostgreSQL 15.20: file mới 27 đạt; toàn bộ 740 đạt với `-W error`; ruff, format, mypy sạch; coverage `app.registrations` 99% khi chạy cả bộ. Đột biến tạm trên `repository.py` (đã khôi phục, `cmp` đúng): 7/8 bị bắt; đảo thứ tự lịch sử `changed_at`/`id` **sống sót cả 740 test** (ghi là gợi ý ở review). #186: delta chỉ tài liệu, không chạy lại. #173: xác nhận mã `_engine` lru_cache không được dọn trong `scheduler_credentials`; review trước của tôi **đã bỏ sót** điểm này.
- **Agent sai / chưa chắc:** bản trích PA2 của tôi bị xáo dòng nên không xác nhận được ánh xạ UC/TC của #189; không tìm thấy câu PA quy định thứ tự lịch sử. #189 cùng các nhận xét là comment, chưa approve chính thức.
- **Còn lại:** SCR-04 chưa có trên remote; Lead chưa phản hồi #180/#181/#60/#65/#53/#157; không có `TRACKING.md` trong repo nên chưa cập nhật tệp đó.
- **Evidence:** comment review #189 (`409b90c`), comment kiểm lại #186 (`f8043b2`), comment bổ sung #173 (`1c3f5d7`), comment #180; commit `a659a69`. Số liệu 740 chạy trên **worktree riêng ở đúng HEAD** của #189 (đã xóa), 740 = 713 + 27; không phải `main`.
- ⚠ LỆCH PA: không có.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-078 · AI-REVIEW-187-190 · 2026-12-20 · Review PR #187 và #190 của Quân (dependency của F09-A)

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Rà `apiFetch` (#187, `de0743f`) và SCR-01/SCR-02/Log Out (#190, `239775b`) với hợp đồng backend F01, PA4 A10, BR-18 và F09-A. Không sửa nhánh của Quân.
- **Cách làm:** đọc diff, đối chiếu `app/auth/router.py`, `schemas.py`, `service.py`, `core/errors.py`; dùng lại kết quả worktree ghép (HEAD không đổi): 41/41 Vitest, typecheck, lint sạch, E2E Chromium đăng nhập thật. Không chạy lại. Hai review đăng dạng comment, chưa approve chính thức.
- **Kết luận:** không có lỗi chặn merge. Góp ý: kiểu `fields` sai so với API (danh sách, không phải record), chưa có route guard, handler 401 chưa dùng (tải lại trang), `account_disabled` giữa phiên không có giải thích. SCR-04 vẫn chưa có trên remote.
- **Agent sai / chưa chắc:** chưa kiểm nhiều trình duyệt hay bàn phím; không có bản PA4 trong repo nên không đối chiếu mã TC; chưa kiểm hành vi khi token hết hạn giữa phiên bằng E2E (chỉ có unit test của Quân).
- **Evidence:** comment review trên #187 (`de0743f`) và #190 (`239775b`); commit `560e637`. Kết quả dựa trên **worktree ghép tạm** (đã xóa), không phải `main`.
- ⚠ LỆCH PA: không có.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-077 · AI-F09A-INTEG-182 · 2026-12-20 · Thử tích hợp F09-A với SCR-01/SCR-02 của Quân (worktree tạm)

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Quân báo SCR-01/02/Log Out và SCR-04 đã có PR; tìm PR, ghép thử để kiểm tích hợp, không sửa nhánh của Quân.
- **Kết quả:** tìm thấy #190 (SCR-01/02/Log Out) và #187 (apiFetch), CI xanh, chưa review/merge. **Không tìm thấy PR hoặc nhánh SCR-04** (không file `EventDetail*` trên remote). Ghép thử trên worktree tạm (đã xóa): 41/41 Vitest, typecheck, lint sạch; E2E Chromium đăng ký/đăng nhập qua giao diện thật rồi tạo, hoàn thành, sửa, tải lại, xóa To-Do và Log Out đều đạt. Kết quả này **không** phải kết quả trên `main`.
- **Agent sai / chưa chắc:** lần chạy backend đầu lỗi do cấu hình tạm sai (`BCRYPT_ROUNDS`, `JWT_LIFETIME_MINUTES` ngoài giới hạn), đã sửa. Để vào trang To-Do tôi điều hướng bằng History API vì chưa có liên kết trong giao diện. Chưa kiểm nút Lưu vào To-Do trong SCR-04 và chưa gắn vào `EventDetailPage.tsx`. Phần phân quyền (Bob/Carol) đã kiểm ở lần trước và có test backend, không lặp lại ở lần này.
- **Evidence / phạm vi kiểm thử:** **worktree ghép tạm** (`feat/CH-182-student-todos` + #187 `de0743f` + #190 `239775b`, đã xóa), 41/41 Vitest (30 của F09-A + test của Quân, không cộng thêm vào số của PR #183); commit ghi nhận `8a7762d`; comment tại #110. Không phải kết quả trên `main`.
- ⚠ LỆCH PA: không có thêm.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-076 · AI-F09A-AUDIT-182 · 2026-12-20 · Đối chiếu audit CampusHub_Tasks v2 với F09-A (#182, PR #183)

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Đọc lại `CampusHub_Tasks.docx` (v2), đối chiếu FR-57/FR-57.1, tên tham số lọc và nguyên tắc Loose Coupling; không thêm nghiệp vụ ngoài đặc tả.
- **Thay đổi:** (1) `GET /api/students/me/todos` chấp nhận cả `academicYear` (quy ước API hiện có: Registrations, Notifications, F07) lẫn `academic_year` (cách viết trong tài liệu nâng cao); thêm ca test cho cả hai cách viết. (2) `create_app(extensions=...)`: router tính năng mở rộng gom vào `EXTENSION_ROUTERS` để gỡ được mà không ảnh hưởng lõi. (3) `tests/integration/test_extension_isolation.py` (3 ca): F01–F07 chạy khi không gắn router mở rộng và khi chưa áp migration `0005`; router được gắn mặc định.
- **Agent tự kiểm:** `test_todos.py` 28 đạt, `test_extension_isolation.py` 3 đạt, mypy sạch trên PostgreSQL 15.20. Toàn bộ backend: 745 đạt (741 + 1 guard Alembic + 3 cô lập), ruff, format, mypy sạch. Chưa chạy lại frontend (không đổi). Thêm `docs/traceability-extensions.md` phân biệt nguồn FR-57, FR-57.1, FR-63, FR-63.1.
- **Agent sai / chưa chắc:** bản đầu của test cô lập xóa route trong `app.router.routes` rồi mong 404, nhưng route còn lại trả 401 vì middleware xác thực; đã đổi sang tham số `extensions`. Test đầu cũng giả định `/api/registrations/me` trả 200 cho tài khoản chưa có MSSV, trong khi đúng là 403 theo F04. Mã **FR-63/FR-63.1** chỉ có trong tài liệu nâng cao v2, không có trong PA2 gốc (PA2 dừng ở FR-62); không sửa `docs/traceability.md` vì file do `scripts/trace.py` sinh cho FR Must; ghi riêng ở `docs/traceability-extensions.md`. Nút Save to To-Do **chưa** được gắn vào SCR-04 vì màn hình này chưa có trên `main`. Lockout (hai cột DB, SCR-01, mốc 4/5 lần sai, 14:59/15:01) chưa viết code, chờ duyệt kế hoạch #181.
- **Evidence / phạm vi kiểm thử:** commit `cdabab2` (`academic_year`, `extensions`, isolation test) và `77c6974` (`docs/traceability-extensions.md`); PR #183, issue #182/#180. Kết quả 745 đạt chạy trên **nhánh riêng** `feat/CH-182-student-todos` (không phải `main`: `main` là 713). Không đếm trùng: 745 = 713 (`main`) + 28 (todos) + 1 (guard Alembic) + 3 (cô lập).
- ⚠ LỆCH PA: tham số `academic_year` so với `academicYear` (đã chấp nhận cả hai); FR-63/FR-63.1 không thuộc PA2 gốc.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-075 · AI-REVIEW-176-186 · 2026-12-20 · Review lại #176, review #186, thứ tự migration F09-A/F01-EXT

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Xem lại delta `48a656e` của #176, review #186 (đo P07 mở rộng), cập nhật mô tả PR #183, kiểm thứ tự Alembic. Không sửa code của PR người khác.
- **Agent tự kiểm:** worktree riêng, PostgreSQL 15.20. #176: `-k TC_95_C -W error --junitxml` 2 đạt, đọc đủ thuộc tính `TC95C.*`. #186: lệnh trong `TESTING.md` → 47 đạt, 5 bỏ qua; tổng hợp 55 JSON → 100 lượt Pass. Alembic: `main` một head; thêm `test_migration_heads.py` đạt (chạy riêng, không chạy lại toàn bộ suite).
- **Agent sai / chưa chắc:** lúc đầu tôi định tin con số "55 thao tác mới" của #186; chỉ khi tách 20 mẫu của #173 mới thấy phần mới là 35 thao tác/80 lượt. Chưa kiểm N4 (Events vẫn 501) và không có đo dưới tải P02.
- **Evidence:** review #176 `48a656e` và #186 `6db31b3` (comment, chưa approve); commit `aa2b696` (`test_migration_heads.py`); PR #183 mô tả đã cập nhật. Lần chạy #186 trên **worktree riêng ở đúng HEAD**; 55 JSON gồm 20 mẫu của #173 và 35 mẫu của #186, không cộng trùng.
- **Cập nhật 20/12 (sau review của Trung Nghĩa ở #186 `f8043b2`):** mục phải sửa 1, 2, 4 của Trung Nghĩa đúng; nhận xét của tôi "có ca âm Disabled/không MSSV cho N7" là nói quá (ca `disabled` không có MSSV, `revision` không có follower, `CancelledByUser`/`RejectedFull` chỉ ở `event_cancel`). Mục 3 (`TypeError` khi nối N4) tôi chưa kiểm chứng. Đã bổ sung comment trên #186; không sửa nhánh của Nhựt Anh.
- ⚠ LỆCH PA: không có.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-074 · AI-F09A-182 · 2026-12-20 · F09-A To-Do List: backend, frontend, migration (#182, PR #183, CR #180) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Cài đặt F09-A (FR-57) gồm bảng `student_todos`, API `/api/students/me/todos`, trang `/student/todos` và `SaveToTodoButton`. Tính năng nâng cao ngoài MVP, chờ CR #180.
- **Kết quả AI tạo ra:** `back-end/app/models/todos.py`, `alembic/versions/0005_student_todos.py`, `back-end/app/todos/` (router, service, repository, schemas), `back-end/tests/integration/test_todos.py`, `front-end/src/todos/` (api, TodoPage, SaveToTodoButton, readme tích hợp SCR-04), `front-end/tests/Todos.test.tsx`.
- **Truy vết:** PA2 FR-57, NFR-10; PA3 ADR-003 (kiểm quyền backend mỗi request); FR-57.1 chỉ có trong tài liệu nâng cao v2.
- **Cách kiểm chứng:** (a) **nhánh riêng** `feat/CH-182-student-todos`, PostgreSQL 15.20: `test_todos.py` 28 đạt; Alembic up/check/down/up sạch; ruff, format, mypy sạch. (b) Frontend: lint, format, typecheck, build đạt, 30/30 Vitest (trước khi sửa là 29). (c) Chromium (Playwright), backend + Vite thật, Auth thật qua API, DB riêng đã xóa: CRUD, lọc học kỳ/năm học, tải lại, cách ly Bob/Alice (404), 401 không token, 403 không MSSV, `SaveToTodoButton` với sự kiện Published và Draft (trang thử tạm không commit).
- **Lỗi / thiếu sót phát hiện:** 3 test fail lần đầu do lỗi trong test (token hết hạn khi đẩy đồng hồ 1 giờ; sự kiện Cancelled thiếu `cancelled_at`; `scalar` trả cột đầu), sửa test không sửa logic. Lần chạy trình duyệt đầu cho thấy giao diện **thiếu chức năng sửa** và ô mô tả/hạn khi tạo, dù FR-57 yêu cầu edit (AI bỏ sót lần đầu). `apiFetch` khai `fields` là record trong khi API trả danh sách; xử lý ở `todoErrorMessage`, không sửa client của Quân.
- **Chỉnh sửa thực tế:** thêm `EditForm`, ô mô tả/hạn, aria-label "Item …", 8 test frontend; đổi nhãn để hết nhầm "Term".
- **Evidence:** commit `aac84d3` (backend + trang), `95b68d4` (sửa, mô tả, hạn, hướng dẫn SCR-04), `aa2b696` (guard Alembic); PR #183 (draft); issue #182; CR #180. Kết quả toàn bộ backend sau các commit về sau xem `AI-F09A-AUDIT-182`.
- **Chưa nghiệm thu:** nút Save chưa gắn vào SCR-04 (chưa có trên remote); chưa kiểm nhiều trình duyệt; chưa có review của người khác. Không khai báo F09-A hoàn thành.
- ⚠ LỆCH PA: bảng `student_todos` (bảng thứ 17) và module `todos` chưa có trong PA3; PA4 loại FR-57 (Deferred); thêm cột `updated_at`; mã FR-63 không có trong PA2 gốc. Đã mở CR #180.
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-073 · AI-PA5-APPX-198 · 2026-12-20 · PA5 Mục 2: phụ lục phần việc và bằng chứng của Sơn (#198) · PA5

- **Thành viên:** Nguyễn Trường Sơn, 24127233 (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Đối chiếu bản nháp PA5 Mục 2 của Trung Nghĩa (sau #195, #197) với trạng thái thật, bổ sung phần việc và bằng chứng của Sơn, ghi rõ các điểm bản nháp đã cũ. Không viết PA5 hoàn chỉnh, không sửa phần của Trung Nghĩa.
- **Kết quả AI tạo ra:** phụ lục D trong `docs/management/pa5-implementation-draft.md` (D.1 đến D.7).
- **Cách kiểm chứng:** danh sách PR đã merge của Sơn lấy từ `gh pr list --author TruongSn --state merged` (15 PR, gồm #178); trạng thái #17, #60, #65, #53, #157, #67 và việc merge #173, #176, #178, #184, #186 đọc từ GitHub ngày 20/12; số liệu F09-A (787 test, 47 Vitest, `alembic heads`) lấy từ lần chạy trên nhánh `feat/CH-182-student-todos` đã gộp `main` (entry AI-F09A-REBASE-182), không phải `main`. Không chạy lại test cho phần này.
- **Lỗi / thiếu sót phát hiện:** bản nháp ghi mốc `bd07202` và nhiều trạng thái đã cũ (F01 frontend, #193 đã merge, #173/#176/#184 đã merge, câu "toàn bộ JSON camelCase" chưa đúng với Events). Tôi chỉ liệt kê, không sửa trực tiếp. Lần commit đầu của chính tôi làm hỏng entry này và STATUS vì viết bằng heredoc không quote (dấu backtick bị shell thay thế); đã phát hiện qua `git show` và sửa bằng commit mới, không force-push.
- **Chưa làm / giới hạn:** không có TC PA4 để gán; F09-A chưa merge và CR #180 chưa duyệt; F01-EXT chưa có code; chưa có người xác nhận.
- ⚠ LỆCH PA: ghi ở D.6 (bảng `student_todos`, `updated_at`, `academic_year`, FR-63 ngoài PA2).
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-072 · AI-SYNC-20-12 · 2026-12-20 · Review PR #173, #176; xác minh dependency; CH-604 (#53, #60, #65)

### AI-071 · AI-CH-505 · 2026-12-20 · CH-505 SCR-04 chi tiết sự kiện · PA5

- **Thành viên:** Hoàng Anh Quân
- **Công cụ/model:** Claude (Sonnet 5.5)
- **Mục đích:** Dựng trang chi tiết sự kiện SCR-04 (`/events/:eventId`): gọi `GET /api/events/{id}`, hiển thị tiêu đề, thời gian, địa điểm, chỗ còn lại, hạn đăng ký, tag, mô tả, trạng thái hủy; xử lý đang tải, 404 và lỗi chung.
- **Truy vết:** CH-505; SCR-04; UC-05
- **Nhánh/PR:** feat/CH-505-event-detail
- **File chính thay đổi:** `front-end/src/events/` (types.ts, EventDetailPage.tsx), `front-end/src/App.tsx`, `front-end/tests/EventDetail.test.tsx`
- **Agent tự kiểm:** `npm run format`, `lint`, `typecheck`, `test` đều pass (6 file, 25 test, trong đó 3 test mới). Tên trường theo camelCase theo quyết định ở #110; ảnh banner chỉ hiển thị khi URL bắt đầu bằng http hoặc https.
- **⚠ LỆCH PA:** Không có.
- **Đề xuất issue mới:** Không có. Nút Đăng ký/Hủy/Theo dõi trên SCR-04 thuộc CH-606 và CH-407, chưa làm trong PR này.
- **Thành viên kiểm tra và chỉnh sửa:** Đã chạy lại 4 lệnh trên máy cá nhân (Node v24.19.0, 25 test pass). Chưa xem với dữ liệu thật vì API chi tiết sự kiện trên main chưa được nối (đang trả 501), và schema sự kiện phía backend chưa rõ có trả camelCase hay không; cần xác nhận với người làm Events.

### AI-070 · AI-CH-107 · 2026-12-20 · CH-107 SCR-01/02 và Log Out · PA5

- **Thành viên:** Hoàng Anh Quân
- **Công cụ/model:** Claude (Sonnet 5.5)
- **Mục đích:** Dựng giao diện đăng nhập (SCR-01), đăng ký (SCR-02) và nút Log Out; thêm AuthProvider giữ trạng thái đăng nhập, gọi API đăng nhập, đăng ký, `/me`, đăng xuất theo hợp đồng F01 (JSON camelCase).
- **Truy vết:** CH-107; UC-01, UC-02; FR-01, FR-02; SCR-01, SCR-02; F01 §6b
- **Nhánh/PR:** feat/CH-107-login-register-ui
- **File chính thay đổi:** `front-end/src/auth/` (types.ts, AuthContext.tsx, useAuth.ts, LoginPage.tsx, RegisterPage.tsx), `front-end/src/ui/Header.tsx`, `front-end/src/App.tsx`, `front-end/src/main.tsx`, `front-end/tests/Auth.test.tsx`
- **Agent tự kiểm:** `npm run format`, `lint`, `typecheck`, `test` đều pass (6 file, 31 test, trong đó 9 test mới cho đăng nhập, đăng ký, Log Out). Đăng ký không có trường MSSV hay chọn quyền (PA2 FR-01, FR-02); returnTo chỉ nhận đường dẫn nội bộ.
- **⚠ LỆCH PA:** Không có.
- **Đề xuất issue mới:** Màn hình hồ sơ `/me` để xin quyền Organizer (UC-03) chưa làm trong PR này; route guard (ProtectedRoute) và thông báo ở SCR-01 khi phiên bị kết thúc vì `account_disabled` giữa chừng cũng chưa làm.
- **Thành viên kiểm tra và chỉnh sửa:** Đã chạy lại 4 lệnh trên máy cá nhân (Node v24.19.0, 31 test pass) và xem trang `/login` trên trình duyệt bằng `npm run dev`. Chưa thử với backend đăng nhập thật; thông báo lỗi dùng tiếng Anh cho thống nhất với các màn hình hiện có.

### AI-069 · AI-CH-801-PA4 · Phạm Nhựt Anh · Codex · 20/12/2026

Chuyển kịch bản thử cá nhân sang fixture của repo. Đối chiếu TC-60 theo 5 và 10 người, kiểm tra cutoff TC-71 và tách kết quả thời gian TC-96 khỏi CI. Đặt secret ngẫu nhiên chỉ trong fixture. Kiểm tra JUnit, snapshot và unit coverage. Khi chạy lại dưới tài khoản Windows khác, pytest không ghi được cache mặc định. Đổi đường dẫn cache và thư mục tạm trong lệnh kiểm tra, xác minh lại 30/30, giữ nguyên cảnh báo thành lỗi. Không sửa logic sản phẩm, cấu hình triển khai hoặc baseline PA.

### AI-068 · AI-CH903-P07 · Phạm Nhựt Anh · Codex · 20/12/2026

Chuẩn hóa phép đo hộp thư theo PA4. Thay dữ liệu Pending thiếu lịch sử bằng đăng ký HTTP trước khi lấp đầy sức chứa. Kiểm tra 5 lần gửi trên cùng tập người nhận cho N8/N9, replay và đối chiếu JSON với JUnit. Giữ N4 ở trạng thái skip khi gặp 501. Theo review của Sơn, tách riêng số liệu của #186 khỏi tổng hai tệp. Không đổi logic ứng dụng.

### AI-067 · AI-CH-903-175 · Phạm Nhựt Anh · Codex · 20/12/2026

Chuyển bài thử TC-95-C vào bộ F07, dùng fixture engine của pytest thay cho import conftest thủ công từng gây lỗi ở thư mục QA. Hook dựa vào bảng INSERT và kiểm tra outcome_key của review. Kiểm chứng bằng hai lượt đối chứng và gây lỗi, Ruff và mypy. Không sửa nghiệp vụ hoặc PA gốc. Theo góp ý của Sơn, dùng record_testsuite_property cho JUnit xunit2 và kiểm tra hai mã giao dịch riêng, không phụ thuộc cờ -s.

### AI-066 · 2026-12-20 · F06-EXT Email Notifications (#192, chờ CR #191) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Triển khai mở rộng sau MVP Mục #7 F06-EXT: cột `users.email_notifications_enabled`, gửi bản sao email bất đồng bộ sau commit qua FastAPI `BackgroundTasks` (SMTP/Resend/Noop) cho `N1–N9`, API `/api/notifications/preferences` và công tắc React `EmailPreferences`.
- **Truy vết:** FR-44, FR-44.1; BR-11; N11; PA3 CMP-05 (§4.3.8, §5.2.3, ADR-002); `#191` (CR), `#192`, `#153`
- **Nhánh / PR:** `feat/CH-192-f06-ext-email-notifications` (chờ CR `#191`)
- **File chính thay đổi:** `.env.example`, `back-end/alembic/versions/0005_email_notifications.py`, `back-end/app/models/identity.py`, `back-end/app/notifications/{email,repository,schemas,service,router}.py`, `back-end/app/events/review_router.py`, `back-end/app/registrations/router.py`, `back-end/app/main.py`, `back-end/tests/unit/test_email_notifications.py`, `back-end/tests/integration/test_email_notifications_api.py`, `front-end/src/notifications/EmailPreferences.tsx`, `front-end/src/App.tsx`, `front-end/tests/EmailPreferences.test.tsx`, `docs/STATUS.md`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `ruff check .` → sạch; `ruff format --check .` → 109 file sạch; `mypy app` → 0 lỗi (48 file); `pytest -q -W error tests/unit/` → 244/244 đạt; `npm run lint` / `format:check` / `typecheck` / `test` (25/25 Vitest) / `build` → đạt; `python -m unittest discover -s scripts/tests` → 24/24 đạt.
  - Lưu ý trung thực: lần chạy đầu phát hiện sync generator dependency `attach_email_background_tasks` gây `ValueError: Token created in a different Context` trên `test_health.py` (đã chuyển sang `async def` giữ cùng asyncio context) và `build_release_task` cần tương thích khi test monkeypatch `get_registration_notifications` 0 tham số (đã sửa giữ tương thích).
  - Chưa làm / còn hạn chế: máy cục bộ không nạp sẵn mật khẩu `TEST_DATABASE_URL`, nên `tests/integration/test_email_notifications_api.py` (gồm mock SMTP `TimeoutError` và downgrade `0005`) được xác minh trên CI GitHub Actions PostgreSQL 15.
- ⚠ LỆCH PA: mở rộng Could-Have ngoài MVP theo `docs/Additional/Tính năng nâng cao.pdf` Mục #7; thêm cột additive `users.email_notifications_enabled` (migration `0005_email_notifications`), theo dõi qua Change Request `#191` và chỉ merge sau khi CR được duyệt.
- **Đề xuất issue mới:** đã mở `#191` (`[CR]`) và `#192` (`[F06-EXT]`), thông báo trên `#153`.
- **Thành viên kiểm tra và chỉnh sửa:** Ngô Trung Nghĩa đã rà lại migration additive `0005_email_notifications`, kiểm tra cơ chế `after_commit`/`after_rollback` với `BackgroundTasks` và kiểm thử mock SMTP `TimeoutError` không làm rollback `participations`/`notifications`; đã xác minh CI GitHub Actions PostgreSQL 15 xanh 7/7 trên PR `#193` (`5961dbc`, 726/726 backend, 25/25 Vitest, 24/24 scripts) và chờ duyệt CR `#191` trước khi merge.

### AI-065 · AI-SYNC-20-12 · 2026-12-20 · Review PR #173, #176; xác minh dependency; CH-604 (#53, #60, #65)

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Đồng bộ `main`, review hai PR của Nhựt Anh, xác minh dependency vừa merge, báo trạng thái CH-604 và CH-802. Không sửa code sản phẩm hay code của PR.
- **Agent tự kiểm:** worktree riêng tại đúng HEAD `1c3f5d7` (#173) và `c7dd2c2` (#176), PostgreSQL 15.20 (cổng 5433). #173: `pytest tests -W error` 750 đạt; P07 20/20 Pass. #176: `-W error` lần 1 714 đạt, 1 lỗi; lần 2 715 đạt. Mutation (đã hoàn nguyên, worktree sạch): bỏ `with_for_update` ở `lock_event` làm `test_TC_71_TC_89_capacity` fail; đảo FIFO làm 4 ca `test_TC_26_63_115` fail; đổi `rollback` thành `commit` trong `core/store.py` làm `test_TC_95_C[rollback]` fail. `main`: pytest 713 đạt, ruff, format, mypy sạch, `scripts/tests` 24/24, frontend 22/22 và build đạt.
- **Agent sai / chưa chắc:** lần chạy đầu của #176 fail một ca CH-302 mà mình chưa đoán trước; chỉ kết luận là lỗi có sẵn sau khi tái hiện trên `main` (2/12 với `-W error`, 0/12 không cờ). Chưa tìm ra nguyên nhân gốc, chỉ quan sát cảnh báo pydantic (#177). Máy này không ghi được `tmp_path` mặc định của pytest nên dùng `--basetemp`.
- **Chưa làm:** không approve chính thức hai PR; không viết code CH-802 (chờ Lead duyệt); không bật cron; không chạy workflow trên GitHub; không đo hosting thật.
- ⚠ LỆCH PA: không có. Ghi nhận: #173 chứa unit test F08 (ngoài MVP theo AGENTS §4) nhưng nằm trong AC của #174; đã nhờ Lead xác nhận.
- **Đề xuất issue mới:** #177 (`needs-triage`).
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-064 · AI-CH903-contracts · Phạm Nhựt Anh · Codex · 20/12/2026

Tách test_registration_data_contracts.py khỏi nhánh ghép để kiểm tra trên main bd07202. Đối chiếu tệp với bản ghép, giữ nguyên test cũ, chạy Ruff, mypy, unit coverage và pytest -W error. Không sử dụng số coverage của nhánh có F08 để báo cáo kết quả trên main.

### AI-063 · AI-CH-302-177 · Phạm Nhựt Anh · Codex · 20/12/2026

Từ báo cáo của Sơn #177 và lỗi alias request tái hiện trên #176, tách phần chuẩn bị tuyến FastAPI khỏi hai POST song song. Bản thử trước dùng khóa trong từng worker. Bản này chuẩn bị cả hai client trước khi tạo worker. Không lọc cảnh báo hay đổi phiên bản thư viện. Đã đối chiếu assertion, chạy lại 12 lần với -W error, Ruff, mypy và kiểm thử script.

### AI-062 · AI-CH-903-N4 · 20/12/2026 · Phạm Nhựt Anh · Codex
- Nhánh test/CH-903-n4-history. Kiểm tra TC-96 sau khi Events hỗ trợ hủy. Bổ sung lịch sử cho dữ liệu N4, đối chiếu lần chuyển trạng thái thứ hai và tập người nhận sau phát lại. Không thay đổi mã ứng dụng hay PA.
- Agent tự kiểm trên PostgreSQL riêng. Lượt đầu 47 đạt, 5 lỗi do thiếu lịch sử. Sau sửa 52/52 đạt, 60 thao tác, 115 lượt nhận, trong đó 15 N4. Không có tải nền P02.
- Thành viên kiểm tra và chỉnh sửa: <chờ thành viên điền>

### AI-061 · AI-CH-011-SCR04 · 20/12/2026 · #110 · Phạm Nhựt Anh
- Codex hỗ trợ kiểm thử tích hợp và chuẩn bị bản sửa trên fix/CH-011-scr04-event-response. Đồng bộ kiểu dữ liệu, màn hình và fixture EventDetail với phản hồi snake_case của Events tại f463458. Không đổi API dùng chung hay baseline PA.
- Trên Edge với FastAPI và PostgreSQL, bản gốc trả HTTP 200 nhưng lỗi Invalid time value. Bản sửa hiện đúng tiêu đề và số chỗ. Vitest 47/47, lint, format:check và build đạt. Sau khi chỉnh kỳ vọng ngày cho các múi giờ, chạy lại 3/3 test EventDetail đạt.
- Giới hạn kiểm tra ở màn hình chi tiết, chưa nghiệm thu thao tác đăng ký hoặc hủy. Chờ Quân rà soát.

### AI-060 · AI-CH-012-F08 · 2026-12-20 · Kiểm thử phiên F08 (#142, #187)

- **Thành viên:** Phạm Nhựt Anh · **Công cụ:** Codex
- **Phạm vi:** test/CH-012-f08-session-codes, front-end/tests/F08Session.test.tsx. Kiểm tra 3 GET và 1 PATCH qua API Client của #187. Giữ 8 ca không có nội dung phản hồi và bổ sung 8 ca 403 có mã lỗi. Không thay đổi mã ứng dụng.
- **Agent tự kiểm:** lint, format:check, typecheck, build và 32/32 Vitest đạt trên de0743f kèm bộ test mới. Thay riêng client bằng bản bd07202 để đối chứng, 4/16 ca phiên F08 thất bại do account_disabled giữ token. Đã khôi phục client. Node 22.15.0 có cảnh báo engines khi cài đặt.
- **Giới hạn:** Mô phỏng fetch và callback đăng nhập. Chưa xác nhận điều hướng thật tới SCR-01. Không đổi baseline PA, không gán mã TC mới. Chờ thành viên kiểm tra.

### AI-059 · AI-CH-108 · 2026-12-20 · CH-108 SCR-13 quản lý tài khoản · PA5

- **Thành viên:** Hoàng Anh Quân
- **Công cụ/model:** Claude (Sonnet 5.5)
- **Mục đích:** Dựng SCR-13 tại `/admin/accounts`: danh sách tài khoản (tìm theo tên, email, MSSV; lọc trạng thái; phân trang 10 dòng), sửa tài khoản (MSSV, quyền Organizer, Admin, trạng thái, ghi chú bắt buộc, bước xác nhận), tab yêu cầu Organizer (duyệt hoặc từ chối kèm ghi chú), và chặn trang khi không phải Admin.
- **Truy vết:** CH-108; UC-03, UC-19; FR-50; SCR-13; F01 §6b
- **Nhánh/PR:** feat/CH-108-admin-accounts
- **File chính thay đổi:** `front-end/src/admin/` (AdminPage.tsx, AccountsPage.tsx, AccountEditor.tsx, OrganizerRequests.tsx, types.ts), `front-end/src/auth/RequireAdmin.tsx`, `front-end/src/App.tsx`, `front-end/tests/` (Accounts, OrganizerRequests, RequireAdmin)
- **Agent tự kiểm:** `npm run format`, `lint`, `typecheck`, `test` đều pass (12 file, 70 test, trong đó 11 test mới). Chỉ gửi các trường thay đổi; `mssv: null` để thu hồi; request dùng `isOrganizer`/`isAdmin`; phân trang chỉ dùng tham số `page`. Lỗi 409 và 422 hiển thị thông điệp của API.
- **⚠ LỆCH PA:** Không có.
- **Đề xuất issue mới:** Tab duyệt tag (FR-52) và việc chọn MSSV từ danh sách sinh viên đủ điều kiện (`GET /api/auth/eligible-students`) chưa làm trong PR này; hiện admin gõ MSSV và backend kiểm tra tính hợp lệ.
- **Thành viên kiểm tra và chỉnh sửa:** Đã chạy lại 4 lệnh trên máy cá nhân (Node v24.19.0, 70 test pass). Chưa thử với backend thật; phần chặn trang chỉ là lớp giao diện, quyền thật do backend kiểm tra.

### AI-058 · AI-CH-804 · 20/12/2026 · Phạm Nhựt Anh · perf/CH-804-event-discovery
- Codex hỗ trợ đo TC-88, UC-04/05, NFR-01 và gộp truy vấn danh sách. Phân trang trước khi nối tag, giữ tổng khi trang vượt phạm vi. Bổ sung 6 ca PostgreSQL cho TC-09.
- Ruff, mypy và 874 test backend với -W error đạt. Hai lượt k6 đối chứng, mỗi lượt 1.800 phản hồi hợp lệ. Tại 25 VU, P95 danh sách 422 xuống 416 ms, lọc 552 xuống 476 ms. Tại 10 VU, danh sách tăng từ 184 lên 190 ms. Chỉ đo trên máy thử, chưa xác nhận P01. Thử nghiệm pool tách riêng, không đổi cấu hình sản phẩm.
- Không đổi PA. Chờ nhóm rà soát mức cải thiện và tính ổn định.

### AI-057 · AI-CH-606 · 2026-12-20 · CH-606 SCR-04 đăng ký, hủy, rút · PA5

- **Thành viên:** Hoàng Anh Quân
- **Công cụ/model:** Claude (Sonnet 5.5)
- **Mục đích:** Thêm khối Registration vào trang chi tiết sự kiện SCR-04: nút Register, Cancel registration, Withdraw request theo `allowed_actions` của API; hủy và rút có bước xác nhận; hiển thị rõ trạng thái Pending (không giữ chỗ), Registered, Rejected Full, Cancelled; sau mỗi thao tác, kể cả lỗi hoặc mất kết nối, tải lại trạng thái từ API.
- **Truy vết:** CH-606; UC-10, UC-11; FR-32; NFR-11; SCR-04
- **Nhánh/PR:** feat/CH-606-registration-actions
- **File chính thay đổi:** `front-end/src/registrations/RegistrationPanel.tsx`, `front-end/src/events/EventDetailPage.tsx`, `front-end/tests/Registration.test.tsx`
- **Agent tự kiểm:** `npm run format`, `lint`, `typecheck`, `test` đều pass (13 file, 79 test, trong đó 5 test mới). Đăng ký gọi `POST /api/registrations/events/{id}` không có body; hủy và rút gọi `POST .../cancel` với `expectedCycle` lấy từ `my_participation.cycle_no`.
- **⚠ LỆCH PA:** Không có.
- **Đề xuất issue mới:** Màn hình kết quả riêng SCR-05 và nút Theo dõi Organizer (CH-407) chưa làm trong PR này; trạng thái hiện hiển thị ngay trên SCR-04.
- **Thành viên kiểm tra và chỉnh sửa:** Đã chạy lại các lệnh trên máy cá nhân (Node v24.19.0, 79 test pass). Chưa thử với backend thật; thông báo lỗi 409 lấy nguyên văn từ API nên cần kiểm lại khi router sự kiện được nối.

### AI-056 · AI-EVENTS-04 · 2026-12-20 · #183 #109 #110 · PA5

- **Thành viên:** Lưu Trọng Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Giải quyết xung đột PR #183, chuẩn hóa `AI-LOG.md`, phê duyệt/đóng các GitHub Issues tồn đọng (vai trò Lead) và nối dependency thật cho `back-end/app/events/router.py`.
- **Truy vết:** CMP-02; `#183`, `#191`, `#185`, `#157`, `#180`, `#153`, `#53`, `#60`, `#65`, `#109`, `#110`; `back-end/app/events/AI_Usage.md` (Bước 8)
- **Nhánh / PR:** `back-end-events`, `feat/CH-182-student-todos` (PR #183)
- **File chính thay đổi:** `back-end/app/events/tags.py`, `back-end/app/events/service.py`, `back-end/app/events/router.py`, `docs/STATUS.md`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `py_compile` đạt (exit code 0) cho `tags.py`, `service.py`, `router.py`, `repository.py`; thay toàn bộ placeholder 501 trong `router.py` bằng dependency thật và chuyển `PrincipalProtocol` sang `@property` tương thích `mypy --strict`.
  - Chưa làm / còn hạn chế: chạy đầy đủ `ruff`, `mypy`, `pytest` trên CI PostgreSQL 15 khi mở PR ghép `back-end-events` vào `main`.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-055 · AI-CH-012b · 2026-12-19 · CH-012 (#142) client session codes · PA5

- **Thành viên:** Hoàng Anh Quân
- **Công cụ/model:** Claude (Sonnet 5.5)
- **Mục đích:** Chỉnh `apiFetch` cho đúng hợp đồng F01 §6b: 401 `invalid_credentials` ở màn đăng nhập không kết thúc phiên; 403 `account_disabled` xóa token và về SCR-01; 403 `forbidden` giữ phiên; không gửi lại request ghi.
- **Truy vết:** CH-012; UC-02, UC-20; F01 §6b
- **Nhánh/PR:** fix/CH-012-client-session-codes
- **File chính thay đổi:** `front-end/src/api/client.ts`, `front-end/tests/client.test.ts`
- **Agent tự kiểm:** `npm run format`, `lint`, `typecheck`, `format:check`, `test` đều pass (5 file, 24 test; `client.test.ts` có 10 test, thêm 3 test cho 403 forbidden, 403 account_disabled, 401 invalid_credentials).
- **⚠ LỆCH PA:** Không có.
- **Đề xuất issue mới:** Không có.
- **Thành viên kiểm tra và chỉnh sửa:** Đã chạy lại 5 lệnh trên máy cá nhân (Node v24.19.0), sửa lại đoạn `throw`/`}` bị thiếu khi dán code. Chưa thử với backend đăng nhập thật; thông báo tài khoản bị khóa ở SCR-01 sẽ làm cùng màn hình đăng nhập.

### AI-054 · AI-F08-142 · Phạm Nhựt Anh · Codex · 19/12/2026

Đồng bộ #155 với ba2ea95 và commit f4d5514 của #172. Giữ nội dung của các thành viên trong STATUS và AI-LOG. Đối chiếu cây mã nguồn với bản thử 7e80a4d, kiểm tra 22 Vitest cùng luồng API và Edge. Kịch bản ban đầu dùng sự kiện quá hạn khiến startup xử lý Pending. Đã đổi fixture sang ngày tương lai và kiểm tra trạng thái trước thao tác. Chưa nghiệm thu giao diện đăng ký và hủy.

### AI-053 · AI-CH-171 · Phạm Nhựt Anh · Codex · 19/12/2026

Phân tích ERESOLVE ở run 50492120612, đối chiếu peer range với phiên bản trước #169. Giữ các cập nhật khác, kiểm tra diff lockfile và cài sạch không dùng force hoặc legacy-peer-deps. Lint, Prettier, typecheck, 6 Vitest và build đạt trên nhánh độc lập.

### AI-052 · AI-REVIEW-PR158 · 2026-12-19 · Review PR #158 (CH-401, #22, refs #108)

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Review PR của Trung Nghĩa (NotificationService) theo yêu cầu review; không sửa code của PR.
- **Agent tự kiểm:** worktree riêng tại 8faa5fb, PostgreSQL 15 (cổng 5433): `pytest -q -W error` → 669 passed; `ruff check`, `ruff format --check`, `mypy app` sạch. Đọc repository/service/router đối chiếu Protocol `Notifications` và hợp đồng #99.
- **Chưa làm:** chưa chạy tranh chấp hai giao dịch song song cùng `outcome_key`; chưa kiểm TC-26/115 với provider thật (thuộc #109).
- ⚠ LỆCH PA: không có.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-051 · AI-CH-604-PREP · 2026-12-19 · CH-604 (#53) · PA5

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Chuẩn bị phần không phụ thuộc môi trường của CH-604 sau khi #154 vào `main` (ff998f1): workflow gọi `POST /api/internal/registrations/release`, lịch 5 phút **chưa bật**.
- **Truy vết:** ADR-005; PA4 B06, TC-26/115
- **Nhánh / PR:** `feat/CH-604-release-workflow` / PR mở sau commit này (refs #53, không đóng issue)
- **File chính thay đổi:** `.github/workflows/release-tick.yml`, `scripts/release_tick.py`, `scripts/tests/test_release_tick.py`
- **Agent tự kiểm:**
  - Lệnh đã chạy (gốc repo): `python -m unittest discover -s scripts/tests` → 24 OK (15 cũ + 9 mới, gồm kiểm workflow không có `schedule`/`cron` đang hoạt động); `mypy --strict scripts/release_tick.py` sạch; `ruff format` đã áp dụng cho hai file mới.
  - Kiểm bằng máy chủ HTTP giả trên 127.0.0.1: header `X-Scheduler-Secret` được gửi, 403/503/500, thân sai, chuyển hướng 307 (không theo), không kết nối được → đều thoát mã ≠ 0 và không in secret.
  - Chưa làm / chưa kiểm: **chưa** chạy workflow trên GitHub (chưa có trên `main`), **chưa** gọi endpoint thật, **chưa** có URL, `SCHEDULER_SECRET`, provider #108. AC "cron chạy trên nhánh mặc định" và "ghi log để đo độ trễ" mới đạt phần log trong mã; phần cron đang tắt có chủ ý.
- ⚠ LỆCH PA: không có.
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test. Entry này chỉ Partially Verified: điều kiện còn thiếu nêu trong mục "Điều kiện còn thiếu" của báo cáo đó; chưa được nâng lên Verified.

### AI-050 · 2026-12-19 · CH-401 (#22, Refs #108) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Triển khai `NotificationService.record_outcome` gắn transaction dùng chung theo hợp đồng `#99` và nối provider thật vào `Registrations` & `PriorityReleaseTask` để mở khóa `#53` (`CH-604`) và `#108`/`#109`.
- **Truy vết:** UC-17; FR-38, FR-42; BR-11, BR-12; NFR-08; PA3 CMP-05, §4.3.8, §5.2.16–5.2.17, ADR-002; `#22`, `#99`, `#108`
- **Nhánh / PR:** `feat/CH-401-notification-service` / PR #158 (`Closes #22`, `Refs #108`)
- **File chính thay đổi:** `back-end/app/main.py`, `back-end/app/notifications/{repository,service}.py`, `back-end/app/registrations/router.py`, `back-end/tests/unit/{test_notification_service,test_registration_boundaries}.py`, `back-end/tests/integration/{test_notifications_record_outcome,test_registration_auth,test_registration}.py`, `docs/STATUS.md`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `ruff check .` → sạch; `ruff format --check .` → 98 file sạch; `mypy app` → 0 lỗi (44 file); `python -m unittest discover -s scripts/tests` → 13/13 đạt; `pytest -q -W error` trên toàn bộ nhóm `notifications` + `registrations` + `attendance` + `statistics` + HTTP concurrency (PostgreSQL 17 cục bộ) → 131 passed, `app/notifications` coverage 95% (`service.py` 100% câu lệnh và nhánh).
  - Lưu ý trung thực: lần chạy toàn bộ 669 ca trên PostgreSQL 17 cục bộ trước khi cập nhật helper `read_app()` và `test_registration_boundaries.py` phát hiện 26 ca dùng `read_app()` lỗi thiếu `JWT_SECRET` (do `build_release_task()` chạy khi có provider thật), 1 ca `test_no_notification_provider_returns_service_unavailable` cần `dependency_overrides` ngoài `monkeypatch`, và 1 ca `test_database_is_postgresql_15` đòi đúng bản PostgreSQL 15 (sẽ kiểm chứng lại đầy đủ trên CI GitHub Actions chạy `postgres:15`).
  - Chưa làm / còn hạn chế: chưa làm API hộp thư/N8/N9/Follow (`#23–#26`) và F07 Admin Reviews (`#40–#42`) — tách sang PR #2 và PR #3; chưa nối `N4` vào `events/router.py` (đã có placeholder `501` trên `main`, chờ nhánh Events nối hợp đồng `#99`).
  - Rà soát sau review nội bộ PR #158: truyền `application.dependency_overrides` vào `build_release_task()` trong lifespan để tránh rò rỉ `_engine()` / `SystemClock()` ở các test HTTP; tối ưu `insert_message_if_absent` dùng `.returning(NotificationMessage)` giảm 1 vòng `SELECT` và bỏ `flush()` thừa; bổ sung kiểm tra `isinstance(notice.kind, NoticeKind)`, mở rộng unit/integration tests cho đủ 8 loại thông báo tự động + 4 trường mismatch + test đồng thời 2 luồng trên PostgreSQL.
- ⚠ LỆCH PA: không có. Giữ nguyên schema `notification_messages` chuẩn PA2 §5.3 / PA3 §5.2.16 (`record_tag_notification` nằm ngoài PA2/PA3 nên không đổi DB trong PR này, báo Lead chốt trên `#108`).
- **Đề xuất issue mới:** không có (mở lại issue gốc `#22` cho PR #1).
- **Thành viên kiểm tra và chỉnh sửa:** Ngô Trung Nghĩa đã tự kiểm tra `NotificationService.record_outcome` không tự commit và giữ nguyên schema `notification_messages` chuẩn PA2/PA3; yêu cầu truyền `application.dependency_overrides` vào `build_release_task()`, tối ưu `INSERT ... ON CONFLICT DO NOTHING RETURNING`, bổ sung test đồng thời và xác minh CI PostgreSQL 15 xanh 7/7 (được Sơn approve) trước khi Lead merge PR `#158`.

### AI-049 · 2026-12-19 · F06 APIs: CH-402..405 (#23, #24, #25, Refs #26) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Triển khai đầy đủ API F06: hộp thư & đánh dấu đọc (`CH-402`), tin tùy chỉnh Organizer `N8` (`CH-403`), phát sóng hệ thống Admin `N9` (`CH-404`), và Follow/Unfollow Organizer + `eligible_follower_ids` chuẩn bị cho `N7` (`CH-405`).
- **Truy vết:** UC-14, UC-15, UC-16, UC-23; FR-39, FR-40, FR-41, FR-42, FR-43, FR-53, FR-54; BR-16, BR-20; NFR-03, NFR-09, NFR-10; PA3 CMP-05 (§4.3.8, §5.2.15–5.2.17, ADR-002, ADR-003); `#23`, `#24`, `#25`, `#26`
- **Nhánh / PR:** `feat/CH-402-405-notifications-api` / PR #159 (`Closes #23`, `Closes #24`, `Closes #25`, `Refs #26`)
- **File chính thay đổi:** `back-end/app/notifications/{schemas,repository,service,router}.py`, `back-end/tests/unit/test_notification_schemas.py`, `back-end/tests/integration/test_notifications_api.py`, `docs/STATUS.md`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Lệnh đã chạy (đợt 1): `ruff check .` → sạch; `ruff format --check .` → 100 file sạch; `mypy app` → 0 lỗi (44 file); `python -m unittest discover -s scripts/tests` → 13/13 đạt; `pytest -q -W error tests/unit/ tests/integration/test_notifications_record_outcome.py tests/integration/test_notifications_api.py --cov=app.notifications --cov-branch` → 245 passed trên PostgreSQL 17 cục bộ, độ bao phủ `app/notifications` **98%** (`router` 100%, `schemas` 100%, `service` 99%, `repository` 95%).
  - Lưu ý trung thực: Trong Task 4, chạy toàn bộ `tests/unit/` phát hiện bản ghi đè Task 2 vô tình bỏ kiểm tra `isinstance(notice.kind, NoticeKind)` và `.returning(NotificationMessage)` từ commit `5ee2126`; đã khôi phục đầy đủ. Review độc lập đợt 1 phát hiện thêm 2 lỗi Important (`mark_read` ghi đè `read_at` khi tranh chấp đồng thời + gọi `tx.session.flush()` ở `service.py`, và `send_to_participants` khóa `events`/trả 404 trước khi kiểm `require_organizer`); đã sửa theo TDD RED→GREEN và chạy lại 245/245 xanh.
  - Sửa sau review đợt 2 (`PR #159`): bổ sung header `Idempotency-Key` tùy chọn cho `N8`/`N9` (tránh lặp thông báo FR-42 / PA4 TC-40, TC-42; trả 409 `outcome_key_conflict` khi trùng khóa khác nội dung, 422 khi khóa rỗng/quá dài); truyền `created_at=self._clock.now()` khi ghi `N8`/`N9` (đảm bảo `readAt >= createdAt` theo `Clock`); giới hạn `le=2**63-1` cho các path ID và `le=100_000` cho `page` tránh 500 tràn `BIGINT`; bổ sung kiểm tra BR-20 ở tầng service, gộp truy vấn đếm `total`/`unread` trong `inbox_page`, dùng `rowcount` trong `mark_all_read`, thêm `populate_existing=True` cho `lock_event`, chia lô `insert_recipients_ignore_duplicates`, và bổ sung 6 unit test + các ca integration test còn thiếu.
  - Kiểm chứng cục bộ sau sửa đợt 2: `ruff check .` → sạch; `ruff format --check .` → 100 file sạch; `mypy app` → 0 lỗi (44 file); `pytest -q -W error tests/unit/` → 233 passed; `python -m unittest discover -s scripts/tests` → 13/13 đạt. **Chưa chạy lại 21 ca integration PostgreSQL cục bộ ở đợt 2** vì biến môi trường `TEST_DATABASE_URL` chưa đặt trong phiên shell hiện tại; cần chạy lại với `TEST_DATABASE_URL` hoặc xác nhận xanh trên CI PostgreSQL 15 của PR #159.
  - Chưa làm / còn hạn chế: Phần phát `N7` khi Admin duyệt lần đầu thuộc `CH-302` (`#41`, PR #3), nên giữ `Refs #26` ở PR này và đóng `#26` ở PR #3.
- ⚠ LỆCH PA: Trả HTTP `404` (thay vì `403` ở PA2 UC-14 E1) khi đánh dấu đã đọc thông báo của người khác nhằm tránh rò rỉ sự tồn tại bản ghi theo NFR-10 và phù hợp PA4 `TC-43` (*"403/404 as designed"*). Giữ nguyên schema DB và chuẩn JSON `camelCase` + múi giờ `Asia/Ho_Chi_Minh` đồng bộ với `auth` và `registrations`.
- **Đề xuất issue mới:** không có (mở lại `#23–#26`).
- **Thành viên kiểm tra và chỉnh sửa:** Ngô Trung Nghĩa đã rà soát quyền sở hữu `N8` (chặn vai trò Organizer trước khi khóa sự kiện), kiểm tra quy tắc riêng tư trả `404` khi đánh dấu đọc tin người khác, yêu cầu bổ sung `Idempotency-Key` chống gửi trùng cho `N8`/`N9` và giới hạn `BIGINT` ở router; đã xác minh CI PostgreSQL 15 xanh 7/7 (`app/notifications` phủ 98%) và đối chiếu commit `3e44c0b` khớp nguyên vẹn trên `main` (`bd07202`) sau khi merge PR `#159`.

### AI-048 · 2026-12-19 · F07 Admin Reviews: CH-301..303 (#40, #41, #42, Closes #26, #108) · PA5

- **Thành viên:** Ngô Trung Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Triển khai đầy đủ F07 Admin Event Reviews (`reviewQueue`, `reviewDetails`, `decideReview` với khóa `events -> event_reviews` và thông báo `N5`/`N6`/`N7`/`N3`), đóng `#26` (`N7` lần đăng đầu) và `#108`, mở khóa `#60` (`CH-802`).
- **Truy vết:** UC-18, UC-23; FR-45..49, FR-51, FR-54; BR-05, BR-16; NFR-03; PA3 CMP-03 (§4.3.6, §5.2.9–5.2.12, ADR-002, ADR-003); `#40`, `#41`, `#42`, `#26`, `#108`
- **Nhánh / PR:** `feat/CH-301-303-admin-reviews` / PR #3 (`Closes #40`, `Closes #41`, `Closes #42`, `Closes #26`, `Closes #108`)
- **File chính thay đổi:** `back-end/app/events/{review_schemas,reviews,review_router}.py`, `back-end/app/main.py`, `back-end/tests/unit/test_review_schemas.py`, `back-end/tests/integration/test_admin_reviews.py`, `docs/STATUS.md`, `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `ruff check`, `ruff format --check`, `mypy` sạch trên toàn bộ file F07 + `app/main.py`; `python -m unittest discover -s scripts/tests` → 13/13 đạt; `pytest -v -W error tests/unit/test_review_schemas.py tests/integration/test_admin_reviews.py --cov=app.events.reviews --cov=app.events.review_router --cov=app.events.review_schemas --cov-branch` → **14/14 đạt** trên PostgreSQL 17 cục bộ (gồm race 2 Admin bằng `Barrier(2)` và thu hồi quyền Admin sau khóa), độ bao phủ F07 **97%** (`review_router` 100%, `review_schemas` 100%, `reviews` 95%).
  - Lưu ý trung thực: Review độc lập cuối nhánh phát hiện 2 lỗi Important: (1) hàng đợi mặc định `GET /api/admin/reviews` không lọc trạng thái mở khiến các bản ghi `Approved`/`Rejected` cũ lấn trang 1 và không tận dụng partial index `ix_event_reviews_queue` — đã sửa mặc định lọc `PendingReview`/`InReview` (thêm tùy chọn `includeDecided=true`); (2) bổ sung kiểm thử còn thiếu cho hạn cutoff `PublishedRevision` (cả `event.cutoff_at` và `proposed_cutoff_at`), quyết định sau `markInReview`, `event_state_conflict`, và kiểm tra DB không biến đổi khi trả 409.
  - Chưa làm / còn hạn chế: Không sửa `events/{service,router,repository,tags}.py` để tránh xung đột nhánh `back-end-events` của Lead; toàn bộ bộ test PostgreSQL 15 đầy đủ được xác minh trên CI của PR.
- ⚠ LỆCH PA: không có. Đặt file F07 trong `back-end/app/events/` đúng PA3 CMP-03 (`docs/ARCHITECTURE.md`) và giữ nguyên schema DB.
- **Đề xuất issue mới:** không có (mở lại `#40–#42`).
- **Thành viên kiểm tra và chỉnh sửa:** Ngô Trung Nghĩa đã rà soát thứ tự khóa `events -> event_reviews` và việc gọi lại `require_admin` cùng `clock.now()` sau khi khóa; yêu cầu sửa mặc định hàng đợi `GET /api/admin/reviews` chỉ lọc attempt đang mở để khớp partial index `ix_event_reviews_queue` và bổ sung test race 2 Admin (`Barrier(2)`) cùng ma trận phân quyền 6 vai trò; đã xác minh CI PostgreSQL 15 xanh 7/7 và đối chiếu bản ghép cùng Nhựt Anh trước khi Lead merge PR `#170`.

### AI-047 · AI-F08-142 · Phạm Nhựt Anh · Codex · 18/12/2026

- Mục tiêu #142 trên `feat/F08-api-client-142` · nối hai màn hình F08 với API Client của Quân và bổ sung F08Session.test.tsx. Giữ nguyên client dùng chung.
- Khi PATCH trả 401 hoặc 403, xóa dữ liệu hiển thị, tránh GET lại và không phát lại thao tác ghi. Giữ hành vi làm mới sau xung đột 409.
- Agent kiểm tra lint, định dạng, TypeScript, build, 22 Vitest và 5 ca Edge trên backend ghép thử Events. Kiểm tra 401 khi hết hạn và sau logout, 403, điểm danh và hoàn tác. Chưa kiểm tra màn hình đăng nhập. Node 22.15.0 có cảnh báo engine khi cài đặt.
- Thành viên cần đối chiếu trước khi tạo PR. Không thay đổi PA gốc.

### AI-046 · AI-CH-603-WIRING · Phạm Nhựt Anh · Codex · 18/12/2026

- Hỗ trợ ghép PriorityReleaseTask vào vòng đời FastAPI và tái sử dụng đăng ký service hiện có. Giữ đường truyền tác vụ tường minh cho kiểm thử.
- Kiểm chứng TC-26/115 trên PostgreSQL 15 với hai cấu hình. Khi có bộ ghi thử, startup xử lý Pending và lần gọi lại không ghi trùng. Khi thiếu provider, hàng chờ giữ nguyên. Không cấu hình secret trong Git.
- 638/638 backend đạt với cảnh báo thành lỗi, Ruff và mypy đạt, 13/13 test script đạt. Chưa kiểm thử provider #108 và lịch chạy thật.

### AI-045 · AI-CH-012 · 2026-12-18 · CH-012 (#142) API client · PA5

- **Thành viên:** Hoàng Anh Quân (người điều khiển Agent)
- **Công cụ / model:** Claude (Sonnet 5.5)
- **Mục đích:** Soạn HTTP client Bearer chung cho frontend (`apiFetch`, `ApiError`, lưu token) và 8 test cho #142.
- **Truy vết:** CH-012 (phần API client); UC-20; FR-05, FR-06; NFR-03; PA4 TC-05, TC-06
- **Nhánh / PR:** `feat/api-client` / PR mở sau commit này
- **File chính thay đổi:** `front-end/src/api/client.ts`, `front-end/src/api/tokenStorage.ts`, `front-end/tests/client.test.ts`
- **Agent tự kiểm:**
  - Lệnh đã chạy trong môi trường của Claude (Node 22): `eslint`, `tsc --noEmit`, `prettier --check`, `vitest run` đều đạt, 14 test.
  - Hành vi đã có test: Bearer qua header, 401 xóa phiên và không gửi lại, 403 giữ phiên, 503/422, mất mạng, 204, lỗi không phải JSON.
  - Chưa làm / còn hạn chế: chưa nối `LoginPage` và `AuthContext` (chờ #14), chưa nối `Attendance.tsx` và `Statistics.tsx`, chưa gọi `setUnauthenticatedHandler` trong `App.tsx`. Token lưu `localStorage` (rủi ro XSS đọc được token, chưa xử lý). PR chỉ là phần API client của CH-012, chưa có router, route guard và trạng thái đăng nhập.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Tự chạy lại `npm run lint`, `typecheck`, `format:check`, `npm test` trên Windows (Node v24.19.0): đều đạt, 14 test. `format:check` ban đầu báo 3 file chưa đúng định dạng, đã chạy `npm run format` để sửa rồi chạy lại đạt. Tự tạo 3 file từ bản Claude soạn.

### AI-044 · AI-CH-101 · 2026-12-18 · CH-101 (#14) · PA5

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Cài đặt `POST /api/auth/register` (UC-01) sau khi Lead duyệt gộp #14–#19 và #10 lúc 17/12 15:59 ([comment](https://github.com/ltnghia2422-bit/CampusHub/issues/14)).
- **Truy vết:** UC-01; FR-01, FR-02; BR-01, BR-03, BR-18; TC-01, TC-02, TC-102
- **Nhánh / PR:** `feat/CH-101-register` / PR mở sau commit này
- **File chính thay đổi:** `back-end/app/auth/{schemas,repository,service,router}.py`, `back-end/tests/integration/test_register.py`
- **Agent tự kiểm:**
  - TDD: viết 40 test trước, chạy RED (38 failed, 2 passed do không phụ thuộc endpoint), rồi cài đặt. Lần cài đặt đầu dùng `Session.begin_nested()` làm `CommitOutsideStoreError` (10 failed); đổi sang savepoint cấp Core `session.connection().begin_nested()` rồi 40 passed. Thêm 2 test nhánh savepoint (tổng 42).
  - Lệnh đã chạy (PostgreSQL 15, cổng 5433): `pytest -q` → 496 passed (baseline main aa960fa: 454); `ruff check .`, `ruff format --check .`, `mypy app` → sạch; `python -m unittest discover -s scripts/tests` → OK.
  - AC đã có test: email chuẩn hóa và duy nhất (TC-02), mật khẩu 8–64 + chữ + số (TC-102, 9 mẫu PWD-01), từ chối mssv/quyền/trường lạ (TC-01, 422), User Active không MSSV không quyền, hash bcrypt không lộ, mật khẩu không bị echo/log, hai đăng ký đồng thời một email → 201 + 409.
  - Chưa làm / còn hạn chế: giới hạn độ dài `fullName`/email PA không quy định nên không đặt. Chưa có review của người khác, chưa có CI cho PR này. Test đồng thời hai luồng không bảo đảm luôn đi vào nhánh savepoint; nhánh đó có test xác định riêng.
- ⚠ LỆCH PA: không có. `GET /me` và các mã `code` lỗi thuộc phần Lead đã duyệt ở #14 (ghi Deviations PA5 khi làm CH-102).
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-043 · AI-CH-102 · 2026-12-18 · CH-102 (#15) · PA5

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Cài đặt `POST /api/auth/login` (UC-02) và `GET /api/auth/me` theo kế hoạch gộp đã được Lead duyệt ở #14. Nhánh xếp trên `feat/CH-101-register` (PR #145) vì cùng sửa `auth/service.py`, `router.py`, `schemas.py`.
- **Truy vết:** UC-02; FR-03, FR-04, FR-06; NFR-04, NFR-05; TC-03, TC-04, TC-79
- **Nhánh / PR:** `feat/CH-102-login` / PR mở sau commit này
- **File chính thay đổi:** `back-end/app/auth/{schemas,repository,service,router}.py`, `back-end/tests/integration/test_login.py`
- **Agent tự kiểm:**
  - TDD: viết 23 test trước, RED 22 failed + 1 passed (test không phụ thuộc endpoint), rồi cài đặt, 23 passed. `AuthService` thêm tham số `tokens` nên cập nhật fixture của test CH-101 (cần `JWT_SECRET` vì router đăng ký giờ phụ thuộc `TokenService`).
  - Lệnh đã chạy (PostgreSQL 15, cổng 5433): `pytest -q` → 519 passed (496 của CH-101 + 23); `ruff check .`, `ruff format --check .`, `mypy app` → sạch; `python -m unittest discover -s scripts/tests` → OK.
  - AC đã có test: JWT ≤ 60 phút và `expiresAt` +07:00 (TC-03), hiệu lực ở 3599s và hết ở 3600s (TC-79), sai mật khẩu / email lạ / Disabled + sai mật khẩu cùng 401 `invalid_credentials` (TC-04), Disabled + đúng mật khẩu 403 `account_disabled`, trống/thiếu/trường lạ 422, mật khẩu được kiểm trước trạng thái, email lạ vẫn băm giả một lần, không lộ hash/secret/mật khẩu trong response và log, không ghi `users`/`token_revocations`.
  - Chưa làm / còn hạn chế: khóa sau 5 lần sai không làm (PA4 loại khỏi MVP). Chưa đo thời gian thực tế giữa email lạ và email đúng, chỉ kiểm có gọi `verify` với dummy hash. `GET /me` đưa vào CH-102 để TC-03 bước 3 có thao tác đọc được bảo vệ; đã nằm trong hợp đồng Lead duyệt. Chưa có review của người khác và CI.
- ⚠ LỆCH PA: `GET /me` và mã lỗi `invalid_credentials` ngoài danh sách thao tác PA3 §4.3.5, đã được Lead duyệt tại #14 (ghi Deviations PA5).
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-042 · AI-CH-103 · 2026-12-18 · CH-103 (#16) · PA5

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Cài đặt `POST /api/auth/logout` (UC-20): ghi thu hồi `jti`, idempotent. Không làm lại dependency phân quyền (đã có từ #141). Nhánh xếp trên `feat/CH-102-login`.
- **Truy vết:** UC-20; FR-05, FR-06; NFR-03, NFR-04; TC-05, TC-78
- **Nhánh / PR:** `feat/CH-103-logout` / PR mở sau commit này
- **File chính thay đổi:** `back-end/app/auth/{repository,service,router}.py`, `back-end/tests/integration/test_logout.py`
- **Agent tự kiểm:**
  - TDD: 10 test viết trước, RED 9 failed + 1 passed (test không phụ thuộc endpoint), sau cài đặt 10 passed.
  - Lệnh đã chạy (PostgreSQL 15, cổng 5433): `pytest -q` → 529 passed (CH-102: 519 + 10); `ruff check .`, `ruff format --check .`, `mypy app` → sạch.
  - AC đã có test: một dòng `token_revocations` đúng `jti`, `user_id`, `exp` (TC-05); replay `/me` ở t0+120s và t0+3599s → 401 (TC-05 bước 4); replay logout → 401, không đổi dữ liệu; đăng nhập lại cấp `jti` khác dùng được; chỉ token được gọi bị thu hồi; không token / token hết hạn / token giả → 401 và không ghi (TC-78); ghi thu hồi lần hai không lỗi (nhánh ON CONFLICT DO NOTHING, test xác định).
  - Chưa làm / còn hạn chế: test hai logout đồng thời chấp nhận 204 hoặc 401 cho yêu cầu đến sau (nếu yêu cầu kia hoàn tất trước khi nó xác thực thì 401 hợp lệ), chỉ khẳng định không 5xx và đúng một dòng. Nhánh `ON CONFLICT` được chứng minh bằng test xác định riêng, không bằng test đồng thời. Chưa có review và CI. Dependency `require_*` đã có test ở PR #141, không làm lại.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-041 · AI-CH-104 · 2026-12-18 · CH-104 (#17) · PA5

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** `PATCH /api/auth/accounts/{id}`: Admin đổi MSSV, quyền Organizer/Admin, trạng thái; ghi `identity_actions`; giữ ≥ 1 Admin Active. Theo kế hoạch gộp mục 5.4 và khóa tư vấn Lead đã duyệt ở #14. Nhánh xếp trên `feat/CH-103-logout`.
- **Truy vết:** UC-03; FR-02, FR-07, FR-08; BR-02, BR-03; TC-08, TC-80
- **Nhánh / PR:** `feat/CH-104-admin-accounts` / PR mở sau commit này
- **File chính thay đổi:** `back-end/app/auth/{schemas,repository,service,router}.py`, `back-end/tests/integration/test_admin_accounts.py`
- **Agent tự kiểm:**
  - TDD: 43 test viết trước, RED 40 failed + 1 passed + 2 skipped (hai skip là đoạn `pytest.skip` vụng của chính tôi trong bảng body không hợp lệ, đã gỡ). Sau cài đặt: 42 passed, 1 failed do test so sánh sai (sắp xếp theo `str`), sửa test, 43 passed ba lần liên tiếp.
  - Lệnh đã chạy (PostgreSQL 15, cổng 5433): `pytest -q` → 572 passed (CH-103: 529 + 43); `ruff check .`, `ruff format --check .`, `mypy app` → sạch.
  - Kiểm chứng đột biến: tạm biến `lock_admin_set` thành no-op thì `test_TC_80_two_sole_admins_stepping_down_at_once_leave_one` **hỏng** (hai Admin tự hạ quyền cùng lúc, cả hai thành công), nên khóa tư vấn là cần thiết. Nhưng hai test "thu hồi lẫn nhau" (P3d) vẫn **đạt** khi không có khóa tư vấn, vì khóa dòng theo thứ tự id đã tuần tự hóa chúng; hai test đó không chứng minh được khóa tư vấn. Đã khôi phục mã và chạy lại: đạt.
  - AC đã có test: chỉ Admin (401/403, Disabled, bị thu hồi giữa chừng, đích không tồn tại 404, người ngoài nhận 403 kể cả khi đích không tồn tại), MSSV phải có trong `eligible_students` (422), chưa dùng (409 `mssv_taken`, kể cả hai Admin cùng gán một MSSV: 200 + 409, một dòng audit), thu hồi MSSV bằng null, một dòng `identity_actions` cho mỗi yêu cầu với before/after đủ cột, note trống 422, no-op không ghi audit, last Admin tuần tự (P3a, P3b, P3c) và đồng thời (20 vòng, không deadlock), thu hồi Organizer không xóa sự kiện (BR-03), Disabled và thu hồi MSSV có hiệu lực ở yêu cầu kế.
  - Chưa làm / còn hạn chế: `GET /accounts`, `/eligible-students`, `/organizer-requests` thuộc CH-105/106. Test đồng thời chạy qua TestClient trong cùng tiến trình (hai luồng, hai session), chưa chạy trên nhiều tiến trình. Chưa có review và CI.
- ⚠ LỆCH PA: PA4 TC-80 P3d nêu yêu cầu thua nhận 409; mã hiện trả **403**: người thắng đã thu hồi quyền Admin của người thua, và một actor không còn là Admin phải bị từ chối (PA3 ADR-003, kế hoạch mục 5.4 bước 3). Kết quả bất biến vẫn đúng (≤ 1 thành công, còn đúng 1 Admin Active). Cần Lead xác nhận hoặc đổi kỳ vọng PA4. Khóa tư vấn `pg_advisory_xact_lock`: ADR-002 chưa nêu, Lead đã duyệt ở #14.
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-040 · AI-CH-105 · 2026-12-18 · CH-105 (#18) · PA5

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** `POST /api/auth/organizer-requests` (gửi yêu cầu, idempotent khi còn Pending) và `POST /api/auth/organizer-requests/{id}/decision` (Admin duyệt/từ chối một lần, có lý do). Theo kế hoạch gộp mục 5.5, 5.6 đã được Lead duyệt ở #14. Nhánh xếp trên `feat/CH-104-admin-accounts`.
- **Truy vết:** UC-03; FR-07, FR-08; BR-02, BR-03; TC-07
- **Nhánh / PR:** `feat/CH-105-organizer-requests` / PR mở sau commit này
- **File chính thay đổi:** `back-end/app/auth/{schemas,repository,service,router}.py`, `back-end/tests/integration/test_organizer_requests.py`
- **Agent tự kiểm:**
  - TDD: 31 test viết trước, RED 32 failed (đếm cả test smoke thừa mà tôi gỡ trước khi cài đặt), sau cài đặt còn 22 failed vì test gửi POST không có body bị 422. Contract ghi `{note?}` nên đã cho phép vắng body (`Body()` tùy chọn), rồi 31 passed ba lần liên tiếp.
  - Lệnh đã chạy (PostgreSQL 15, cổng 5433): `pytest -q` → 603 passed (CH-104: 572 + 31); `ruff check .`, `ruff format --check .`, `mypy app` → sạch; `python -m unittest discover -s scripts/tests` → OK.
  - AC đã có test: mỗi người ≤ 1 yêu cầu Pending (lặp lại → 200 cùng id; hai yêu cầu đồng thời 10 vòng → luôn 200 + 201, một dòng Pending; nhánh dự phòng `uq_organizer_requests_pending` bằng test xác định), duyệt và từ chối cần lý do không rỗng (422 cho cả hai, TC-07 P2a/P2b), quyết định một lần (409 `already_decided`), duyệt ghi `organizer_enabled` và đúng một `identity_actions` cùng giao dịch, từ chối không đổi quyền và không ghi audit, người đã là Organizer gửi lại → 409 `already_organizer`, gửi lại sau Rejected → 201 mới, hai Admin quyết định cùng một yêu cầu → 200 + 409, quyết định đồng thời với gửi yêu cầu không có 5xx (15 vòng), Admin bị thu hồi → 403, thu hồi Organizer về sau giữ sự kiện (BR-03).
  - Chưa làm / còn hạn chế: không chạy kiểm chứng đột biến cho PR này (khác CH-104), nên chưa chứng minh được test đồng thời bắt được lỗi nếu bỏ khóa `users`. Test đồng thời hai luồng trong một tiến trình. `GET /organizer-requests` thuộc CH-106. Yêu cầu "không gỡ được Admin cuối" của AC đã được CH-104 bảo đảm ở `PATCH /accounts/{id}`; PR này không thể gỡ Admin. Chưa có review và CI.
- ⚠ LỆCH PA: `409 already_organizer`, gửi lại sau Rejected, body tùy chọn: chưa được PA quy định, nằm trong danh sách Lead đã duyệt ở #14 (ghi Deviations PA5).
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-039 · AI-CH-106 · 2026-12-18 · CH-106 (#19) · PA5

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** `GET /api/auth/accounts`, `/eligible-students`, `/organizer-requests` cho Admin (UC-19): tìm, lọc, phân trang 10 dòng. Nhánh xếp trên `feat/CH-105-organizer-requests`.
- **Truy vết:** UC-19; FR-50, FR-51 (và FR-02/07/08 cho màn hình SCR-13); TC-50, TC-51
- **Nhánh / PR:** `feat/CH-106-admin-lists` / PR mở sau commit này
- **File chính thay đổi:** `back-end/app/auth/{schemas,repository,service,router}.py`, `back-end/tests/integration/test_admin_lists.py`, `docs/STATUS.md`
- **Agent tự kiểm:**
  - TDD: 33 test viết trước, RED 32 failed + 1 passed (test không phụ thuộc endpoint). Lần cài đặt đầu chưa qua mypy (8 lỗi kiểu) và ruff; sửa kiểu và định dạng, không sửa test; sau đó 33 passed.
  - Lệnh đã chạy (PostgreSQL 15, cổng 5433): `pytest -q` → 636 passed (CH-105: 603 + 33); `ruff check .`, `ruff format --check .`, `mypy app` → sạch; `python -m unittest discover -s scripts/tests` → OK.
  - AC đã có test: chỉ Admin (401, 403 cho Organizer và Admin Disabled) trên cả ba danh sách; tìm theo tên/email/MSSV không phân biệt hoa thường, `%` `_` `\` được hiểu theo nghĩa đen, q trống bị bỏ qua, không khớp → trang rỗng 200; lọc trạng thái và capability (student/organizer/admin) và kết hợp; hiển thị cờ `isStudent`/`canOrganize`/`canAdminister`, không lộ hash; phân trang 10 dòng theo id tăng dần, trang quá cuối rỗng; `page` ≤ 0, không phải số, `pageSize` và tham số lạ → 422; eligible-students chỉ MSSV chưa gán, kèm `schoolEmail` suy ra; organizer-requests có applicant, decidedBy, thứ tự `submittedAt, id`; gọi danh sách không ghi gì.
  - Chưa làm / còn hạn chế: `ILIKE '%…%'` không dùng chỉ mục, chấp nhận với quy mô nhóm (chưa đo hiệu năng, NFR-01 chưa kiểm). Không có test cho `total` khi dữ liệu thay đổi giữa hai lần gọi. Chưa có review và CI. Hạng mục F01 còn lại ngoài issue này: frontend SCR-01/02/13 (Quân).
- ⚠ LỆCH PA: `GET /eligible-students`, `GET /organizer-requests`, 422 cho `page` sai, thứ tự sắp xếp: PA chưa quy định, nằm trong danh sách Lead đã duyệt ở #14 (ghi Deviations PA5).
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-038 · AI-CH-F01-VERIFY · 2026-12-18 · F01 + CH-010 (#14–#19, #10), CH-802/807/604 (#60, #65, #53) · PA5

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Kiểm chứng tích hợp cô lập của 7 PR (#145–#151) và rà dependency CH-802/807/604. Không sửa mã sản xuất.
- **Nhánh / PR:** worktree cục bộ `integration/f01-ch010-local` (= #151 + #148, không đẩy lên remote); entry này nằm trong PR #151
- **Agent tự kiểm:**
  - PR: cả 7 CI + CodeQL 7/7 xanh, MERGEABLE, chưa có review/comment. Mỗi PR đúng 1 commit riêng, phạm vi đúng. #148 xung đột `AI-LOG.md` với chuỗi (đã giải trong cây tích hợp, giữ cả hai mục).
  - Cây tích hợp (không phải `main`): `pytest -q` 652 passed (PostgreSQL 15, cổng 5433); ruff, format, mypy sạch; Alembic up/down/up/check sạch (DB riêng `campushub_int_mig`, không có migration mới). Coverage `app.auth` + `app.seed` (có nhánh): 98% tổng. Chưa phủ: `repository.py` 139, 187 và `service.py` 230, 340, 359 (nhánh ràng buộc khác bị ném lại, người dùng/yêu cầu biến mất giữa chừng), `seed.py` 137-147, 151 (hàm `main()` của CLI, chỉ kiểm đường lỗi cấu hình bằng tay).
  - Khóa: chỉ `change_account` ghi tập Admin và luôn qua `pg_advisory_xact_lock` khi đổi `isAdmin`/`status` hoặc đích là Admin; seed chỉ thêm Admin; `_grant_organizer` chỉ đổi cờ Organizer.
  - Rà an ninh tĩnh (không cần cloud): không SQL dựng chuỗi, không secret cứng trong file theo dõi, không log bí mật, `.env` không trong git. Chưa chạy bandit/pip-audit (chưa cài).
  - Phát hiện: toàn bộ route Events/Tag trả 501 "not wired" (cả main) nên ma trận CH-802 phần Events bị chặn; `create_app()` không truyền `release_task` nên `/api/internal/registrations/release` luôn 503 trên môi trường thật (chặn CH-604).
  - Hạn chế: kiểm chứng đột biến chỉ làm cho CH-104; test đồng thời chạy hai luồng trong một tiến trình, chưa nhiều tiến trình; chưa có E2E với frontend.
- ⚠ LỆCH PA: TC-80 P3d (403 so với 409) và seed tag không qua `TagService`: đã đăng phân tích trên #17 và #10, chờ Lead.
- **Đề xuất issue mới:** nối `PriorityReleaseTask` vào `create_app` (Registrations); nối `EventService`/`TagService` (Events). Chưa tạo, chờ Lead phân công.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-037 · AI-CH-010 · 2026-12-18 · CH-010 (#10) · PA5

- **Thành viên:** Nguyễn Trường Sơn (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Script seed `python -m app.seed`: 10 tag mặc định, Admin đầu tiên từ biến môi trường, MSSV chỉ khi được yêu cầu. Theo quyết định Lead ở #10 (comment 17/12 15:59).
- **Truy vết:** FR-08, FR-52; D02; BR-17
- **Nhánh / PR:** `feat/CH-010-seed` (tách từ `main` aa960fa, độc lập với chuỗi CH-101…103) / PR mở sau commit này
- **File chính thay đổi:** `back-end/app/seed.py`, `back-end/tests/integration/test_seed.py`, `.env.example`
- **Agent tự kiểm:**
  - TDD: 16 test viết trước, RED do chưa có `app.seed` (lỗi import khi thu thập test), sau cài đặt 16 passed.
  - Lệnh đã chạy (PostgreSQL 15, cổng 5433): `pytest -q` → 470 passed (main 454 + 16); `ruff check .`, `ruff format --check .`, `mypy app` → sạch. Đường lỗi cấu hình của CLI chạy thật (`SEED_ADMIN_EMAIL` thiếu mật khẩu → thoát mã 2, không traceback). Chưa chạy seed thật trên DB đã migrate ngoài test.
  - AC đã có test: đúng 10 tag lấy từ `DEFAULT_TAGS`, chạy lại nhiều lần không trùng và không đổi id/hash, tag có sẵn khác hoa thường/khoảng trắng không bị tạo thêm, Admin Active có `admin_enabled`, không MSSV/Organizer, tài khoản đã có email này không bị nâng quyền hay đổi mật khẩu, cấu hình sai dừng trước khi ghi, MSSV chỉ vào `eligible_students` và mặc định không seed, mật khẩu không xuất hiện trong báo cáo/lỗi.
  - Chưa làm / còn hạn chế: hai lần chạy seed đồng thời chưa có test riêng (dựa vào `ON CONFLICT DO NOTHING`). Mã ngoài request nên đi thẳng vào bảng thay vì qua service module.
- ⚠ LỆCH PA: danh sách tag lệch PA4 TAG-01 ba tên (Workshop, Seminar, Club Activity thay cho Culture, Sports, Community), Lead đã chọn dùng `DEFAULT_TAGS`. ⚠ LỆCH QUYẾT ĐỊNH #10: Lead yêu cầu gọi `TagService.seed_default_tags()`, nhưng trên `main` chưa có repository SQL cho `TagRepositoryProtocol` (router tag còn 501 "not wired"), nên script dùng `DEFAULT_TAGS` và `INSERT … ON CONFLICT DO NOTHING`. Đã hỏi Lead trong PR.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-036 · AI-CH-601-AUTH · Phạm Nhựt Anh · Codex · 16/12/2026

- Sau #141, nối get_current_principal và RegistrationsIdentity cho UC-10–13 và F08. Cập nhật hợp đồng OpenAPI F04/F05 và hướng dẫn client #142. Không sửa Auth hoặc schema DB.
- Năm ca mới phát hiện dependency tạm và hợp đồng thiếu Bearer trước sửa. Hai ca cũ cần fixture Auth và kỳ vọng 401 khi thiếu token. Sau sửa 454/454 test đạt. Ruff, format, mypy và scripts đạt.
- Kiểm tra quyền, thu hồi phiên, không ghi dở khi thiếu #108. Một ca dùng mock thông báo để tạo dữ liệu, sau đó bỏ override để kiểm tra hủy. Smoke độc lập không thay dependency. Cần review và kiểm thử lại với provider thật.

### AI-035 · 2026-12-16 · AI-LOG (chưa gắn issue) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Rà AI-LOG cho công việc 14–15/12 và bổ sung mục còn thiếu.
- **Truy vết:** AGENTS §10; quy tắc ghi của file này
- **Nhánh / PR:** `feat/CH-111-auth-dependencies` (fast-forward tới `375abb5`) / commit tài liệu riêng trong PR của #111 (chưa commit tại lúc bổ sung)
- **File chính thay đổi:** `docs/ai-usage/AI-LOG.md`
- **Agent tự kiểm:** đối chiếu transcript phiên 15/12, comment/PR/issue qua `gh`, bản nháp và evidence ngoài repo. Không chạy test (chỉ sửa tài liệu).
- **Kết quả:** thêm AI-013…022, bổ sung cập nhật cho AI-002…005; phát hiện comment duyệt #111 ngày 15/12 14:17Z.
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):** người điều khiển yêu cầu từ nay cập nhật AI-LOG song song với công việc.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-034 · 2026-12-16 · #111 implementation · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Triển khai phần Auth của #111 theo kế hoạch Lead duyệt ngày 15/12 (comment 7737985879), TDD.
- **Truy vết:** #111; FR-05, FR-06; NFR-03, NFR-04; UC-20; PA3 CMP-02, ADR-003; PA4 một phần TC-05, TC-06, TC-78, TC-79, TC-87; mã HTTP theo A9
- **Nhánh / PR:** `feat/CH-111-auth-dependencies`; PR #141 (`Closes #111`). CI lần đầu: job `checks` đỏ vì mô tả PR thiếu `Closes #`, đã sửa; backend, frontend, CodeQL đạt; lần hai 7/7 đạt. Bàn giao: https://github.com/ltnghia2422-bit/CampusHub/issues/111#issuecomment-7758073101; review yêu cầu Lead và Anh Phạm. Chưa có phê duyệt mới cho #14, #10, #67 nên không làm tiếp F01/CH-010
- **File chính thay đổi:** `back-end/app/auth/{principal,repository,service,dependencies,adapters}.py`, `auth/readme.md`, `tests/unit/test_identity_service.py`, `tests/integration/{identity_support,test_identity,test_auth_dependencies}.py`, `docs/STATUS.md`
- **Agent tự kiểm:** baseline `375abb5`: 372 passed, ruff, format, mypy, Alembic (gồm 0004) up/check/down/up, 13 test script. Sau thay đổi: 449 passed với `-W error` trên PostgreSQL 15; `app/auth` phủ 100% dòng và nhánh; ruff, format, mypy, Alembic sạch. Mutation: bỏ `populate_existing` làm 2 test đỏ. mypy xác nhận guard và Registrations khớp hợp đồng. Không chạy lại kiểm chứng frontend (không sửa frontend).
- **Kết quả:** `IdentityService`, `Principal`, dependency và adapter; chưa nối router của Events/Registrations.
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):**
  - Lần chạy baseline đầu hỏng vì kích hoạt venv trong Git Bash làm mất PATH; chạy lại bằng Python của venv.
  - Test đọc lại dữ liệu lúc đầu không bắt được lỗi (identity map giữ tham chiếu yếu); sửa test rồi kiểm bằng mutation.
  - `test_identity.py` viết sau service nên xanh ngay; chỉ test đọc lại dữ liệu được chứng minh bằng mutation.
  - Tự rà thấy Swagger bỏ qua header `Authorization`; thêm khai báo Bearer (test đỏ trước).
  - Một test gắn nhầm mã TC-107 (test đọc roster); đã đổi tên, không gán TC.
- **Sau khi mở PR (16/12):** ghép thử `main` + #141 + `back-end-events` `cea686c` trong worktree tạm với `EventService` thật: 481 passed; thu hồi quyền giữa request vẫn hủy được sự kiện cho tới khi Events gọi `require_owner(tx)`. Đính chính hướng dẫn: chỉ 2 thuộc tính cần `@property`, không phải 3. Comment: https://github.com/ltnghia2422-bit/CampusHub/pull/141#issuecomment-7758295909
- **Chưa kiểm chứng / giới hạn:** chưa nối Events trên nhánh chính; không khóa dòng `users` khi kiểm quyền; TC PA4 mới đạt một phần, chưa có test hệ thống.
- ⚠ LỆCH PA: `require_owner` nhận `owner_id` thay vì `Event` (Lead đã duyệt); các hàm `require_*` trả `AccountView` thay vì `User` của PA3 C5 để không lộ `password_hash` và model cho module khác.
- **Đề xuất issue mới:** `events/router.py::_raise_http` bọc lỗi hai lần (đã nêu trong kế hoạch #111, chờ Events owner xác nhận)
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-033 · AI-CH-903-135 · Phạm Nhựt Anh · Codex · 15/12/2026

#135 · Phân biệt COMPLETED và NOT_PLANNED khi tính tiến độ và xét phụ thuộc. Chỉ coi milestone đã biết có toàn bộ issue hoàn thành là đủ điều kiện. Cần đối chiếu AC với PR và CI.

Bốn test hồi quy phát hiện lỗi trước sửa. Sau sửa 13/13 test scripts đạt, Ruff đạt. Đối chiếu GitHub cho F01 thấy 0/8 hoàn thành và 8 đóng không làm. Chưa có review độc lập.

### AI-032 · AI-CH-903-99 · Phạm Nhựt Anh · Codex · 15/12/2026

UC-10/11 · Chuẩn hóa N1, N2 và PendingFullFailure theo #99. Caller truyền recipients và NoticeData qua tx hiện tại. Cần ghép provider #108 và Auth #111.

Ghép thử backend với back-end-events 130965d, 422/422 kiểm tra local, gồm 27 ca hợp đồng, 12 ca F07 mô phỏng. Auth và Notifications dùng fixture. N4 còn adapter. Đã sửa body PendingFullFailure theo đặc tả.

### AI-031 · AI-CH903-unit · 15/12/2026 · CH-903 · PA5 · Phạm Nhựt Anh · Codex

- Bổ sung 33 ca unit F04/F05, đo coverage trước và sau, rà cảnh báo. Dùng httpx2 trong dev vì Starlette 1.10 cảnh báo khi chuyển sang httpx. Gọi /health chưa xử lý hết khởi tạo router, nên chuẩn bị OpenAPI trước khi chạy các worker tranh ghế. Giữ nguyên barrier và kiểm tra DB.
- Kiểm chứng trên c267275 cùng thay đổi local, PostgreSQL 15.20. Pytest -W error đạt 364/364, unit riêng 173/173. Ruff, format, mypy và 9 test scripts đạt. Chưa có review của thành viên cho phần thay đổi này.

### AI-030 · AI-CH-128 · Phạm Nhựt Anh · Codex · 15/12/2026

Thống kê theo chủ sự kiện, chỉ đếm cặp hiện tại. GET /api/events/{event_id}/stats và /api/organizers/me/stats. Hai trang /organizer/stats và /organizer/events/:eventId/stats hoạt động độc lập với điểm danh khi có Auth và service. Chờ ghép vào SCR-08, SCR-10.

1 ca PostgreSQL với nhiều bước gồm kiểm tra 403, dữ liệu rỗng, hủy và đăng ký lại. 3 Vitest đạt, build, lint, format và mypy đạt. Dùng fixture Identity.

### AI-029 · CH-903 · 15/12/2026 · #122 · Phạm Nhựt Anh · Codex

- TC-06/24/25/27/31/62. Tách bốn ca hồi quy Registrations dùng fixture hiện có trên main. Kiểm tra trạng thái DB và khóa thông báo sau khi gọi lặp.
- Lượt đầu đặt lần đăng ký lại đúng cutoff nên bị từ chối. Đã sửa thời gian giả lập về trước cutoff, giữ nguyên quy tắc nghiệp vụ. Kiểm chứng bằng pytest trên PostgreSQL 15, Ruff và mypy.
- Kiểm tra ghép với #119 và #121 trên bản sao cục bộ. Tách vị trí ghi nhật ký và trạng thái để giữ đủ nội dung ba nhánh.

### AI-028 · CH-801 · 15/12/2026 · #124 · Phạm Nhựt Anh · Codex

- TC-27/60/65 và một phần TC-89. Chuyển năm kịch bản HTTP từ bộ QA local sang fixture có sẵn trên main. Tách ứng dụng theo người dùng khi tranh ghế, giữ chung DB, không thêm dependency hoặc mã ứng dụng.
- Kiểm chứng bằng pytest và PostgreSQL 15. Đối chiếu PID, thứ tự lấy khóa, trạng thái HTTP, số ghế, lịch sử và thông báo. Identity và Notices dùng fixture kiểm thử.

### AI-027 · 2026-12-15 · Audit repository, baseline môi trường (ghi bổ sung ngày 16/12 từ lịch sử phiên và comment GitHub) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Kiểm tra tiến độ, phân công và chất lượng trước khi làm #111; dựng môi trường test.
- **Truy vết:** AGENTS §3, §7; PA1–PA4
- **Nhánh / PR:** `feat/CH-111-auth-dependencies` tạo từ `c267275`
- **File chính thay đổi:** không có file trong repo
- **Agent tự kiểm:** trên worktree sạch: `ruff check`, `ruff format --check`, `mypy app` sạch; `pytest` không DB 140 passed, 191 skipped; 9 test scripts OK; Vitest 1 passed, build đạt. Với PostgreSQL 15 thật: hai lần đầu 140 passed, 191 errors (cấu hình kết nối test sai), sau khi sửa **331 passed**; Alembic `check` không có thay đổi.
- **Kết quả:** baseline áp dụng cho `c267275` (migration 0001–0003); chưa gồm migration 0004 merge sau đó.
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):** Cài Bun toàn cục (npm) và khởi động lại claude-mem; hook Stop/PostToolUse chưa kiểm chứng. Thư mục `.git/worktrees/wt-main` còn sót do Windows từ chối xóa.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-026 · 2026-12-15 · #111 (ghi bổ sung ngày 16/12 từ lịch sử phiên và comment GitHub) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Lập kế hoạch kỹ thuật phần Auth của #111 và xin duyệt.
- **Truy vết:** FR-06, NFR-03, NFR-04; PA3 CMP-02, ADR-002, ADR-003; PA4 TC liên quan phân quyền
- **Nhánh / PR:** `feat/CH-111-auth-dependencies` / chưa có commit, chưa có PR
- **File chính thay đổi:** không có file trong repo
- **Agent tự kiểm:** đối chiếu issue, PA2/PA3/PA4, `core/`, interface của Events và Registrations. Chưa có code.
- **Kết quả:** đăng kế hoạch 12:30Z; Lưu duyệt 14:17:47Z (4 điểm: kiểm quyền trong `tx`; `require_owner(tx, principal, owner_id)`; token hỏng → 401; chỉ đọc `token_revocations`).
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):** người điều khiển yêu cầu phân tích rủi ro thu hồi quyền sau khi tạo snapshot, đối chiếu mã HTTP với contract, không mở rộng sang toàn bộ F01.
- ⚠ LỆCH PA: `require_owner` nhận `owner_id` thay vì `Event` (Lead đồng ý, phải ghi trong PR).
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-025 · 2026-12-15 · F01: CH-101…106 (#14–#19), #134 (ghi bổ sung ngày 16/12 từ lịch sử phiên và comment GitHub) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Rà phân công chính thức, soạn kế hoạch gộp F01 và đề xuất hợp đồng API F01.
- **Truy vết:** UC-01/02/03/19/20; FR-01…08, FR-50, FR-51; BR-01/02/03/18; CMP-02; SCR-01/02/13; PA4 TC-01…08, 50, 51, 78…80, 102
- **Nhánh / PR:** comment tại #14 (kế hoạch, hợp đồng), #111 (liên kết), #134; không commit
- **File chính thay đổi:** không có file trong repo; `draft-f01-plan.md`, `draft-f01-api-contract.md`, `draft-tracking-and-defect.md` ngoài repo
- **Agent tự kiểm:** đối chiếu `Task_Asignment.md` (dòng 13, 26, 63), CODEOWNERS, backlog, PA2/PA3/PA4, models và migration 0001. Chưa có code nên chưa kiểm bằng test.
- **Kết quả:** kế hoạch và hợp đồng đã đăng, chờ duyệt. CH-101…106 vẫn đóng, chưa khôi phục tracking.
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):** **AI sai:** kết luận F01 chưa có người phụ trách và mở #134 khi chưa đọc `Task_Asignment.md`; người điều khiển phát hiện, #134 đã đính chính và đóng. Đổi thứ tự khóa thay đổi quyền Admin sang `pg_advisory_xact_lock` để tránh deadlock; bổ sung kiểm quyền trong `tx`, savepoint/IntegrityError.
- ⚠ LỆCH PA: các mục ghi "ĐỀ XUẤT" (endpoint ngoài PA3 §4.3.5, mã lỗi dạng chuỗi, advisory lock, 422 cho `page` sai) chưa được duyệt, chưa triển khai.
- **Đề xuất issue mới:** #134 (đã đóng, không thực hiện)
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-024 · 2026-12-15 · CH-010 (#10), CH-901 (#67), CH-604 (ghi bổ sung ngày 16/12 từ lịch sử phiên và comment GitHub) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Lập kế hoạch seed (Admin đầu tiên, 10 tag, MSSV mẫu) và hỏi phạm vi cloud.
- **Truy vết:** FR-08, FR-52, BR-17, D02, D06; PA3 §5.2.7
- **Nhánh / PR:** comment tại #10 và #67; không commit
- **File chính thay đổi:** không có file trong repo; bản nháp `draft-ch010-seed-plan.md` ngoài repo
- **Agent tự kiểm:** đối chiếu PA2/PA3/PA4 cho danh sách tag; chưa viết hay chạy script seed.
- **Kết quả:** đã đăng hai câu hỏi, chưa có trả lời tại thời điểm ghi; kế hoạch seed chưa đăng, chưa được duyệt.
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):** CH-010 không bắt buộc chờ CH-103; không tự đặt 5 tên tag còn lại.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-023 · 2026-12-15 · PR #130, #99, #136 (ghi bổ sung ngày 16/12 từ lịch sử phiên và comment GitHub) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Pre-review PR #130 (NoticeData/recipients của Registrations) và tách lỗi còn lại.
- **Truy vết:** #99, ADR-002, AGENTS §5; PA2 bảng thông báo (N1, N2)
- **Nhánh / PR:** comment tại PR #130; issue #136; không commit
- **File chính thay đổi:** không có file trong repo
- **Agent tự kiểm:** đọc diff và file tại `2015b03`, đối chiếu #99/PA2, `git merge-tree` với `main`, xem CI. **Không chạy test của nhánh PR**; không phải approve.
- **Kết quả:** nêu 2 điểm bắt buộc sửa (ngôn ngữ N1/N2, N1 thiếu giờ bắt đầu). PR merge lúc 13:26:20Z, ngay trước nhận xét, nên đã ghi #136; #136 đóng sau PR #137.
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):** bổ sung comment nêu PR đã merge trước nhận xét và chuyển điểm sửa sang #136.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** #136
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-022 · 2026-12-15 · #135 (ghi bổ sung ngày 16/12 từ lịch sử phiên và comment GitHub) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Ghi defect `scripts/status.py` tính issue CLOSED `not_planned` là đã xong.
- **Truy vết:** P0-05 (`scripts/status.py`)
- **Nhánh / PR:** issue #135; sửa do thành viên khác ở PR #138
- **File chính thay đổi:** không có file trong repo
- **Agent tự kiểm:** đọc `scripts/status.py`; không sửa mã, không tự kiểm bản sửa của PR #138.
- **Kết quả:** đăng #135; issue đã CLOSED (COMPLETED) sau khi PR #138 merge.
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):** người điều khiển yêu cầu chỉ đề xuất, không sửa ngoài phạm vi.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** #135
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-021 · 2026-12-15 · CH-006 (#6), CH-007 (#7–#9), CH-802 (#60), CH-805 (#63), CH-807 (#65) (ghi bổ sung ngày 16/12 từ lịch sử phiên và comment GitHub) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Chuẩn bị evidence PA5 phần của Sơn, ma trận phân quyền và checklist OWASP.
- **Truy vết:** PA2 FR-03, FR-05, NFR-03…05, BR-13, BR-18; PA3 CMP-02, CMP-07, ADR-002…004; CH-802/805/807
- **Nhánh / PR:** không có commit, không PR
- **File chính thay đổi:** không có file trong repo; ngoài repo: `evidence-ch006-ch007.md`, `evidence-ch805-static-analysis.md`, `matrix-ch802-authorization.md`, `checklist-ch807-owasp.md`, `pa5-implementation-evidence-son.md`
- **Agent tự kiểm:** đọc PR, commit, CI qua GitHub API và đọc code. Không chạy lại test trong bước này; số 331 passed là của lần chạy trước cùng ngày trên `c267275`.
- **Kết quả:** có bản tổng hợp; CH-802/807 mới là tài liệu chuẩn bị, chưa thực hiện kiểm thử. Ghi nhận PR #81, #82, #104, #105 không có review của người và `main` từng đỏ CI sau khi merge.
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):** người điều khiển yêu cầu ghi cả giới hạn kiểm chứng, không lập thêm kế hoạch F01.
- ⚠ LỆCH PA: không có thay đổi mới
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test. Entry này chỉ Partially Verified: điều kiện còn thiếu nêu trong mục "Điều kiện còn thiếu" của báo cáo đó; chưa được nâng lên Verified.

### AI-020 · AI-CH-129 · Phạm Nhựt Anh · Codex · 15/12/2026

Mở rộng sau MVP. Trang /organizer/events/:eventId/attendance, GET /api/events/{event_id}/attendance và PATCH /api/events/{event_id}/participants/{user_id}/attendance. Chỉ chủ sự kiện Published và Registered, có expectedCycle. Bộ lọc và số liệu toàn sự kiện, tỷ lệ null khi chưa có điểm danh. Migration 0004_attendance từ 0003. Nhờ Sơn rà migration và thứ tự khóa. Chưa áp dụng vào DB nhóm.

110 kiểm thử PostgreSQL gồm 4 ca mới và downgrade. Vitest 3/3, frontend build, lint, format và mypy đạt. Chưa có E2E với Auth thật.

### AI-019 · AI-CH903-review · Phạm Nhựt Anh · Codex · 15/12/2026

Sửa nội dung N1/N2 và giao diện F08 sau góp ý #130. Đối chiếu PA2 trang 39, #99 và AGENTS §5. Tái hiện 7 lỗi kỳ vọng trước khi sửa, kiểm tra ngày giờ qua nửa đêm, khóa outcome, từ chối kind ngoài phạm vi và retry qua PostgreSQL. Sau sửa đạt 372/372 Pytest với -W error, 6/6 Vitest và 1 kịch bản Playwright với fixture. Test tiêu đề dạng markup ở F08 không chứng minh màn hình hộp thư F06 đã an toàn.

### AI-018 · AI-EVENTS-03 · 2026-12-15 · #99 #101 #109 #110 #111 · PA5

- **Thành viên:** Lưu Trọng Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Review 6 GitHub Issues đang mở (#99, #101, #108–#111), triển khai đầy đủ `SqlAlchemyEventRepository` & `SqlAlchemyTagRepository` và bổ sung unit tests cho `EventService` & `TagService`.
- **Truy vết:** UC-04..09, UC-18, UC-19; FR-09..23; CMP-02; `back-end/app/events/AI_Usage.md` (Bước 7)
- **Nhánh / PR:** `back-end-events`
- **File chính thay đổi:** `back-end/app/events/repository.py`, `back-end/tests/unit/test_events_service.py`, `back-end/tests/unit/test_tags_service.py`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `py_compile` đạt (exit code 0) cho cả 3 file; đóng issue #101 và cập nhật comment trên #99, #109, #110, #111.
  - Chưa làm / còn hạn chế: `ruff`, `mypy`, `pytest` chưa cài trong môi trường local tại thời điểm chạy, xác minh tiếp trên venv/CI.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-017 · 14/12/2026 · #120 · Phạm Nhựt Anh · Codex

- CH-903 · Phân biệt mã FR với NFR trong script truy vết PA5. Thêm kiểm thử hồi quy và sinh lại bảng từ backlog.
- Kiểm chứng bằng test thất bại trên mã cũ, 9 test scripts đạt sau sửa, hai lần sinh cho cùng SHA-256. Đối chiếu 18 liên kết bị loại với cột Truy vết của backlog. Còn đủ 53/53 FR Must có issue.

### AI-016 · 2026-12-14 · #100, #111 (ghi bổ sung ngày 16/12 từ lịch sử phiên và comment GitHub) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Điều tra repository (chỉ đọc), làm rõ phụ thuộc của #111 và hỏi tiếp #100.
- **Truy vết:** PA2 FR-01…08, FR-52; PA3 CMP-02, §5.2; AGENTS §2, §6
- **Nhánh / PR:** comment tại #111 và #100; không commit
- **File chính thay đổi:** không có file trong repo (file tạm ngoài repo)
- **Agent tự kiểm:** đọc issue/PR/code qua `gh`, trích PA2–PA4 bằng `pdftotext`; kiểm lại comment đã đăng khớp bản nháp. Không chạy test.
- **Kết quả:** đăng 2 comment; #100 đã đóng. Phát hiện PA2/PA3 không có chức năng xóa tag (liên quan `ON DELETE` của #111).
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):** không có
- ⚠ LỆCH PA: yêu cầu `ON DELETE CASCADE` và endpoint xóa tag nằm ngoài PA2/PA3, đã hỏi Lead.
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-015 · 2026-12-14 · #109, PR #119 (ghi bổ sung ngày 16/12 từ lịch sử phiên và comment GitHub) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Rà tĩnh transaction và khóa khi hủy sự kiện.
- **Truy vết:** UC-09; FR-19; ADR-002; TC-19/68/69/70/89/106
- **Nhánh / PR:** comment tại #109; không commit, không submit review
- **File chính thay đổi:** không có file trong repo
- **Agent tự kiểm:** đọc diff tại `5083dde`, đối chiếu code Registrations và PA2/PA3/PA4. **Không chạy test**; số 331 pass là của tác giả PR.
- **Kết quả:** không thấy lỗi chặn; nêu 3 điểm tích hợp (IdentityService, `record_outcome`, đường ghi sức chứa). PR #119 merge 15/12.
- **Điều chỉnh trong phiên (theo chỉ đạo của người điều khiển hoặc tự sửa):** người điều khiển yêu cầu phân biệt nhận xét tĩnh với lỗi runtime, không approve.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-014 · 2026-12-13 · #109, CH-602, CH-603 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ / model:** Codex
- **Mục đích:** Bổ sung cancel_for_event dùng chung Tx, hủy đúng cycle, rút Pending, FIFO và hai cách gọi tick.
- **Truy vết:** UC-09/10/11, FR-19/25/26/29–31, ADR-002/005. TC-25/26/29/30/31/59/62–67/89/95-B/106/107/115.
- **Nhánh local:** feat/CH-601-event-cancellation-109 → feat/CH-602-cancellation → feat/CH-603-priority-release. Chưa mở PR.
- **File:** app/registrations, app/main.py, .env.example, tests/integration/test_registration.py.
- **Tự kiểm:** PostgreSQL 15.20, 306 test backend đạt, coverage registrations 96%. Ruff, format, mypy và 8 test scripts đạt. Một cảnh báo Starlette về httpx.
- **Giới hạn:** Events chưa có repository. TC-71 chưa chạy đủ luồng revision. TC-89 mới kiểm các thao tác tranh khóa phía đăng ký. Adapter test cho Auth và Notifications. Route hủy chưa nối dependency thật, startup cần truyền release_task và lịch gọi chờ CH-604. Chưa nghiệm thu deployment.
- **Thành viên kiểm tra và chỉnh sửa:** Chờ review.

### AI-013 · 2026-12-13 · CH-601 · PA5

- **Thành viên:** Phạm Nhựt Anh
- **Công cụ / model:** Codex
- **Mục đích:** Triển khai request_participation trên PostgreSQL 15, kiểm replay, rollback, tranh ghế và release sau commit theo #101.
- **Truy vết:** UC-10, FR-24/25/27/28, NFR-02/08, SD-01, TC-24-A/B, TC-27, TC-31, TC-58, TC-60, TC-64 và TC-95-A.
- **Nhánh / PR:** feat/CH-601-registration, chưa mở PR. AI-006 thuộc PR #103.
- **File chính thay đổi:** back-end/app/registrations/{service,schemas,repository}.py và test unit, integration tương ứng.
- **Agent tự kiểm:** Ruff, format, mypy app đạt. 280 test backend đạt, coverage app.registrations 97%. TC-60 chạy 20 lượt mỗi mức 5/10 session. 8 test scripts đạt.
- **Giới hạn:** Dùng Protocol cho Identity, Notifications và Release. Adapter test ghi N1 trong cùng Tx. Chờ #99, Auth, release thật và API contract. Chưa có HTTP endpoint hay nghiệm thu toàn hệ thống.
- **Thành viên kiểm tra và chỉnh sửa:** Chờ review.

### AI-012 · 2026-12-13 · chưa có issue (đề xuất `feat/CH-006-security-core`) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Lõi bảo mật trong `core/`: băm và kiểm tra mật khẩu bằng bcrypt, cấp và xác thực JWT, cấu hình bảo mật. Không làm API, `auth/service`, tra `token_revocations`, `Principal` hay khóa tài khoản sau 5 lần sai.
- **Truy vết:** PA2 FR-03, FR-05, NFR-04, NFR-05, BR-13, BR-18; PA3 CMP-02, ADR-003, §4.3.5 (`login`, `authenticate`), §5.2.6; AGENTS §5. Dành cho CH-101…103 (các issue này đang CLOSED, chưa làm)
- **Nhánh / PR:** `feat/CH-006-security-core` (tách từ `origin/main`, không chứa commit của nhánh DB) / chưa mở PR
- **Số thứ tự:** dùng AI-005 vì AI-004 đã dành cho PR #104 (nhánh DB) chưa merge.
- **File chính thay đổi:** `back-end/app/core/passwords.py`, `back-end/app/core/tokens.py`, `back-end/app/core/config.py`, `back-end/pyproject.toml`, `.env.example`, `back-end/tests/unit/test_passwords.py`, `test_tokens.py`, `test_config.py`
- **Quyết định đã chốt (người điều khiển duyệt kế hoạch):** nhánh trên; `bcrypt>=5.1,<6` và `PyJWT>=2.15,<3` (không passlib; PA3 không chỉ định thư viện); băm `bcrypt(base64(sha256(NFKC(mật khẩu))))`; `SecuritySettings` và `get_security_settings()` tách khỏi `Settings` để Alembic và test DB không cần `JWT_SECRET`; HS256 là hằng trong code, leeway 0, work factor 12, trần JWT 60 phút.
- **Điểm PA không nói, lựa chọn của Agent (đã nêu trong kế hoạch):** HS256; SHA-256 trước bcrypt vì bcrypt 5 ném `ValueError` quá 72 byte mà BR-18 cho 64 _ký tự_; NFKC; "chữ" là `str.isalpha()`, "số" chỉ 0-9; cấm ký tự điều khiển, không cắt khoảng trắng; hết hạn khi `now >= exp`; mọi lỗi giải mã gom một `InvalidTokenError` thông điệp chung; `sub` chỉ nhận số thập phân chuẩn (không `007`, `+7`, chữ số không phải ASCII).
- **Khác kế hoạch (ghi trung thực):**
  - Cấm cả ký tự thay thế đơn lẻ (surrogate, loại `Cs`) bên cạnh ký tự điều khiển: kế hoạch chỉ nêu ký tự điều khiển, nhưng chuỗi đó không mã hóa được UTF-8 và sẽ làm `hash` ném lỗi.
  - `JWT_SECRET` mẫu trong `.env.example` là `change-me`, cố ý ngắn hơn 32 ký tự: sao chép nguyên văn thì ứng dụng từ chối chạy cho tới khi thay, tránh một secret mẫu hợp lệ lọt vào môi trường thật.
  - Lần chạy `ruff` đầu có 4 lỗi ở code/test (2 dòng quá dài, 2 cảnh báo S105 nhầm trên dữ liệu test, đã đánh dấu `noqa`) và một cảnh báo `InsecureKeyLengthWarning` của PyJWT trong test HS384 (đã dùng secret test dài hơn); không có lỗi hành vi.
- **Agent tự kiểm:**
  - Lệnh đã chạy (DB cổng 5433, không chạm cổng 5432): `ruff check .` sạch; `ruff format --check .` sạch; `mypy app` sạch (34 file); `pytest -ra` → 158 passed, 0 failed, 0 skipped. Test không đặt `JWT_SECRET` trong môi trường vẫn pass nên `Settings` và Alembic không bị ảnh hưởng.
  - Đo bcrypt rounds=12 trên máy dev (Intel Core, Windows, Python 3.13.11): băm trung bình 222 ms, kiểm tra trung bình 223 ms (7 lần, bỏ lần khởi động). **Chưa đo trên máy chạy Render.**
  - Chưa làm / còn hạn chế: chưa push, chưa có CI; `auth/` còn phải tra `token_revocations`, đọc lại tài khoản, dựng `Principal`, dùng `dummy_hash` khi email không tồn tại; chưa có issue riêng cho phần việc này.
- ⚠ LỆCH PA: không có. Ghi chú: PA3 gán việc xác thực JWT cho CMP-02 (`auth/`); code đặt phần nguyên thủy không cần DB ở `core/` (theo `Task_Asignment.md` §2.1) và để `auth/` gọi.
- **Đề xuất issue mới:** tạo issue (nhãn `needs-triage`) cho lõi bảo mật này, hoặc gộp vào CH-102; CH-101…103 đang CLOSED dù chưa làm.
- **Cập nhật 16/12 (Agent, từ evidence 15/12):** đã push và mở PR #105, merge `3289b2e` (người merge `ltnghia2422-bit`); thay cho dòng "chưa mở PR" và "chưa push, chưa có CI" ở trên. Các lần CI cuối của PR và merge commit có `backend` và `frontend` đỏ; `main` xanh lại từ `06bfc55`. Chỉ có review của bot; cảnh báo CodeQL #1 đã bị dismiss "false positive". bcrypt chưa đo trên Render.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền: Trường Sơn xác nhận (a) đã tự chạy lại ruff, mypy, pytest trên máy mình; (b) đồng ý SHA-256 + NFKC và các định nghĩa chữ/số/ký tự cấm ở trên; (c) đo lại thời gian băm bcrypt trên môi trường Render.>

### AI-011 · 2026-12-13 · CH-007b (#8), CH-007c (#9) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Khôi phục CH-007b (6 bảng sự kiện, migration `0002`) và CH-007c (5 bảng tham gia/follow/thông báo, migration `0003`) từ PR #83 và #84 đã đóng chưa merge; chỉ lấy phần DB (models, migration, test tích hợp), bỏ phần CI/docs.
- **Truy vết:** PA3 §5.2.7–5.2.17, §5.3.2, ADR-002; PA2 BR-04…BR-09, BR-11, BR-16, BR-17, FR-52; TC chưa gắn (bản PA4 chưa có trong repo)
- **Nhánh / PR:** `feat/CH-007-db-schema` / PR thay thế #83 và #84 (số PR ghi trong thân PR)
- **File chính thay đổi:** `back-end/alembic/versions/0002_event_tables.py`, `back-end/alembic/versions/0003_participation_tables.py`, `back-end/app/models/{events,participation,constraints}.py`, `back-end/app/models/{identity,__init__}.py`, `back-end/tests/integration/`
- **Nguồn đã đối chiếu:** PA3 §5.2.7–5.2.17 và §5.3.2 (đọc PDF bằng `pdftotext`, xem ảnh trang khi mất ký hiệu ≥); PA2 BR/FR liên quan; `pr-83`, `pr-84`; `table.md` của Lưu trên nhánh `back-end-events`; PR #103 §4 của Nhựt Anh. Không có đặc tả bảng của Ngô Trung Nghĩa để đối chiếu (3 bảng thông báo/follow chỉ đối chiếu với PA3).
- **Quyết định đã chốt (người điều khiển chọn, Agent không tự quyết):**
  - CHECK cutoff 24–168 giờ ở DB cho `events.cutoff_at` và `event_reviews.proposed_cutoff_at`, không có default ở DB.
  - Không seed 10 tag trong migration này: PA2/PA3 chỉ nêu tên 5 trong 10 tag, việc seed thuộc CH-010.
  - FK dùng `NO ACTION`, không `CASCADE`; `reviewer_id`, `decision_note`, `decided_at` NULL cho tới khi có quyết định cuối (`decision_complete`).
  - Giữ `uq_tag_requests_pending` (thêm ngoài §5.3.2), `first_change_only` và `cycle_no >= 1`, `change_no >= 1` (diễn giải bổ sung §5.2.14), `event_reference` (chỉ N9 có `event_id` NULL), không thêm `updated_at`, không thêm CHECK `follower_id <> organizer_id`.
  - Helper CHECK chuyển sang `app/models/constraints.py`, không đổi hành vi.
- **Agent tự kiểm:**
  - Lệnh đã chạy (cổng 5433): `alembic upgrade head`, `downgrade base`, `upgrade head` đều exit 0; `\dt` ra 17 bảng gồm `alembic_version`; sau `downgrade 0002` còn 12 bảng, sau `downgrade base` chỉ còn `alembic_version`. `ruff check` và `ruff format --check` sạch; `mypy app` sạch (35 file); `pytest -ra` → 112 passed, 0 failed, 0 skipped (test PostgreSQL chạy thật trên `campushub_test`).
  - Đã đối chiếu `\d` của `events`, `event_reviews` và 5 bảng CH-007c với PA3 §5.3.2: đủ index và CHECK.
  - CI: bước tách `ci.yml` khỏi PR #83 làm job `backend` đỏ ở lần đẩy đầu (guard `_test` trong `conftest.py` được giữ, nhưng `ci.yml` vẫn trỏ database `campushub`); Agent không lường trước điều này khi lấy chọn lọc. Đã sửa bằng commit `ci: use a _test database name for integration tests (CH-007)` (3 dòng, giống #83); job `backend` xanh sau đó.
  - Chưa làm / còn hạn chế: CI chưa chạy lúc ghi mục này; chưa gắn mã TC PA4; seed tag (CH-010); không có đặc tả của Trung Nghĩa cho 3 bảng thông báo/follow.
- **Sự cố trong phiên (ghi trung thực):**
  - Cổng 5432 đã bị một PostgreSQL cục bộ (không thuộc dự án) chiếm nên `docker compose up` lỗi; người điều khiển đổi `.env` sang cổng 5433. Agent không kết nối cổng 5432.
  - Lần nạp `.env` đầu báo `line 10: Tests: command not found` và `DATABASE_URL` không vào môi trường. Theo người điều khiển, dòng comment bị dính vào `DATABASE_URL`; họ đã sửa. Agent không đọc `.env` (một lệnh in tên biến để chẩn đoán bị hệ thống chặn, Agent không làm cách khác).
  - Log của `alembic` trống nên kết quả migration được kiểm bằng exit code và `\dt` (không có dòng `Running upgrade`).
  - Đợt đầu máy chưa bật Docker Desktop, `docker compose` không kết nối được daemon.
- ⚠ LỆCH PA: không sửa PA; bổ sung và diễn giải cần reviewer xem: (1) `uq_tag_requests_pending` ngoài §5.3.2; (2) `decision_complete` chặt hơn PA3 (cột quyết định phải NULL khi còn mở); (3) `first_change_only`, `cycle_no >= 1`, `change_no >= 1` là diễn giải §5.2.14; (4) CHECK cutoff ở DB trong khi §5.2.18 nói backend áp dụng; (5) `event_reference` buộc mọi kind khác N9 phải có `event_id` (PA3 chỉ nói N9 không có); (6) không seed tag.
- **Đề xuất issue mới:** CH-010 cần chốt 5 tên tag còn lại; xác nhận phiên bản PA3 gốc (PR #103 nhắc bản 139 trang, repo có 123 trang, người điều khiển báo bản docx và PDF khớp §5); #8 và #9 đang CLOSED dù PR #83/#84 chưa merge.
- **Cập nhật 16/12 (Agent, từ evidence 15/12):** PR #104 merge `bc2dba6` (người merge `ltnghia2422-bit`), không có review của người. CI `backend` trên merge commit đỏ ở `ruff check`; `main` xanh lại từ `06bfc55`. Migration 0004 (PR #133, của thành viên khác) chưa được kiểm trong lần chạy 331 test.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền: Trường Sơn xác nhận (a) đã tự chạy lại alembic up/down/up và test trên máy của mình; (b) đồng ý 6 điểm ở mục LỆCH PA; (c) việc sửa `.env` ở trên là do mình làm.>

### AI-010 · AI-EVENTS-01 · 2026-12-13 · CH-events-tags · PA5

- **Thành viên:** Lưu Trọng Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Hoàn thiện Back-end quản lý tag cho Admin (CRUD), hook gửi thông báo đơn xin tag, tìm kiếm `#tag` / lọc nhiều tag / sắp xếp (`sort_by`) và tạo bộ 19 ca kiểm thử UX/UI trong `test_case.md`.
- **Truy vết:** UC-04, UC-06, UC-19; FR-09, FR-10, FR-11; CMP-02; `back-end/app/events/AI_Usage.md` (Bước 1–4)
- **Nhánh / PR:** `back-end-events`
- **File chính thay đổi:** `back-end/app/events/schemas.py`, `back-end/app/events/tags.py`, `back-end/app/events/router.py`, `back-end/app/events/test_case.md`, `back-end/app/events/AI_Usage.md`
- **Agent tự kiểm:**
  - Rà soát hiện trạng `tags.py`, `router.py`, `schemas.py`, `service.py`; bổ sung `TagCreate`, `TagUpdate`, `EventSortBy`, `TagSortBy`, `extract_hashtag_filters`, CRUD tag Admin (`POST/PUT/DELETE /api/admin/tags`) và hook thông báo trong transaction.
  - Tạo 19 test case UX/UI trong `test_case.md` và ghi nhận phần Front-end còn thiếu.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** Xử lý tag nhiều từ có khoảng trắng khi tìm `#tag`; hiển thị số sự kiện đang gắn tag trước khi Admin xóa.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-009 · AI-EVENTS-02 · 2026-12-13 · #101 · PA5

- **Thành viên:** Lưu Trọng Nghĩa (người điều khiển Agent)
- **Công cụ / model:** Antigravity (Gemini)
- **Mục đích:** Hoàn thiện Issue #101 (`allowed_actions` cho SCR-04), chuyển `EventError`/`TagError` kế thừa `AppError`, sửa lỗi CI Ruff và lập `Plan_v3.md` cùng 4 GitHub Issues (#108–#111).
- **Truy vết:** SCR-04, UC-05; `#101`, `#108`, `#109`, `#110`, `#111`; `back-end/app/events/AI_Usage.md` (Bước 5–6)
- **Nhánh / PR:** `feat/events`, `back-end-events`
- **File chính thay đổi:** `back-end/app/events/schemas.py`, `back-end/app/events/service.py`, `back-end/app/events/tags.py`, `back-end/app/events/router.py`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `ruff check` (sửa `E501`/`UP042` sang `StrEnum`), `ruff format`; tạo trực tiếp 4 issue #108–#111 qua `gh` CLI và gom tài liệu kế hoạch vào `Plan_v3.md`.
- ⚠ LỆCH PA: không có
- **Đề xuất issue mới:** #108, #109, #110, #111
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>

### AI-008 · 2026-12-05 · CH-007a (#7) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Models và migration cho 5 bảng danh tính.
- **Truy vết:** PA3 §5.2.1–5.2.6, §5.3.2; TC chưa gắn
- **Nhánh / PR:** `feat/CH-007a-identity-models` / PR của #7
- **File chính thay đổi:** `back-end/app/models/`, `back-end/alembic/versions/0001_identity_tables.py`
- **Agent tự kiểm:** `ruff check`, `ruff format --check`, `mypy app` sạch; `pytest` local 21 passed, 31 skipped (**test PostgreSQL chưa chạy cục bộ**, chỉ chạy trên CI). Ruff báo nhầm S106 ở dữ liệu test, đã đánh dấu `noqa`. AI để `.env.example` trỏ test vào database phát triển (test sẽ xóa dữ liệu), tự phát hiện và tách sang `campushub_test`.
- ⚠ LỆCH PA: không có. Diễn giải do AI chọn: email chuẩn hóa = chữ thường, không khoảng trắng đầu/cuối; yêu cầu Pending không được có cột quyết định.
- **Cập nhật 16/12 (Agent, từ evidence 15/12):** PR #82 merge `8939025`, tác giả tự merge, không có review của người. Test PostgreSQL chưa chạy cục bộ lúc đó nay nằm trong lần chạy 331 passed và Alembic up/down/`check` trên `c267275` (AI-015).
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-007 · 2026-12-05 · CH-006 (#6) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Cài đặt CMP-07: cấu hình, session, ranh giới giao dịch, Clock, lỗi chuẩn.
- **Truy vết:** PA3 CMP-07, §4.2, ADR-002, ADR-004; PA2 D03, BR-13; TC chưa gắn
- **Nhánh / PR:** `feat/CH-006-core` / PR của #6
- **File chính thay đổi:** `back-end/app/core/`, `back-end/tests/`
- **Agent tự kiểm:** `ruff check`, `ruff format --check`, `mypy app` sạch; `pytest` local 21 passed, 3 skipped (test PostgreSQL chỉ chạy trên CI). Lần chạy đầu ruff và mypy mỗi lệnh báo 1 lỗi, đã sửa.
- ⚠ LỆCH PA: không có. `TransactionalStore` mới có `begin/commit/rollback`.
- **Cập nhật 16/12 (Agent, từ evidence 15/12):** PR #81 (`feat/CH-006-core`) merge `ad4034b`, tác giả tự merge, không có review của người. Phần test PostgreSQL bị skip cục bộ nay nằm trong lần chạy 331 passed trên `c267275` (AI-015).
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-006 · 2026-12-05 · Phase 0 (#1–#4, #71–#79) · PA5

- **Thành viên:** Nguyen Truong Son (người điều khiển Agent)
- **Công cụ / model:** Claude Code (Claude Sonnet 5.5)
- **Mục đích:** Thực thi Phase 0 theo `docs/management/ke-hoach/06-prompt-claude-code-phase0.md`.
- **Truy vết:** PA1 1.6 (quản trị repo); PA3 ADR-001, ADR-004; CH-001…004; P0-01…08
- **Nhánh / PR:** `chore/phase0` / xem PR "Phase 0"
- **File chính thay đổi:** `AGENTS.md`, `docs/process/`, `.github/`, `back-end/`, `front-end/`, `scripts/`
- **Agent tự kiểm:**
  - Lệnh đã chạy: backend `ruff check`, `ruff format --check`, `mypy app` sạch; `pytest` local 1 passed, 1 skipped (không có DB), CI 2 passed. Frontend `lint`, `format:check`, `typecheck`, `build` sạch, `test` 1 passed. `unittest scripts/tests` 8 passed.
  - CI: PR #80 xanh; 6 nhánh thử cố ý hỏng đều đỏ đúng bước, đã xóa. Lần thử test backend đầu đỏ nhầm ở ruff (AI viết `assert False`), đã làm lại.
  - Hook: 4 thao tác thử trong Claude Code đều bị chặn; `SessionStart` chỉ mới chạy trực tiếp.
  - Sự cố: ổ C đầy làm `npm install` thất bại; chuyển cache và file tạm sang ổ D theo yêu cầu người dùng.
  - Tạo 9 issue #71–#79 trên GitHub.
  - Chưa làm / còn hạn chế: `docker compose up`, `/context`, chạy quy trình bằng Codex, mục cần admin, nhập Jira
- ⚠ LỆCH PA: readme của `auth/` (back-end và front-end) cho nhập MSSV khi đăng ký, trái PA2 FR-01/02; đã sửa theo PA2.
- **Thành viên kiểm tra và chỉnh sửa:** Ghi bởi Agent theo yêu cầu trực tiếp của Sơn (20/12/2026), không phải do Sơn tự gõ: Sơn đã đọc báo cáo tổng hợp `docs/management/ai-log-son-verification-results.md` và chấp nhận kết quả kiểm chứng của Agent; Sơn chưa tự chạy lại test.

### AI-005 · CH-601 HTTP · Phạm Nhựt Anh · Codex

- FR-24/25/27/28, UC-10. Thêm POST /api/registrations/events/{eventId}, ánh xạ lỗi dùng chung với hủy và kiểm tra OpenAPI. Chấp nhận body trống hoặc {}. Principal do dependency cung cấp.
- Kiểm tra HTTP TC-24/27/28/58/61 trên PostgreSQL 15 với adapter. Toàn backend 312 test đạt, coverage registrations 97%. Ruff, format, mypy và 8 test scripts đạt. Chưa tích hợp Auth, Notifications hoặc bàn giao FE.
- Bàn giao #110 · Đối chiếu bốn route và 14 schema với app.openapi(), bổ sung OpenAPI cùng ví dụ SCR-04/05/06/10 trong docs/design. Chờ Quân và Lead xác nhận CH-011.

### AI-004 · CH-702 · Phạm Nhựt Anh · Codex

- UC-13, FR-36/37. Truy vấn lịch sử theo tài khoản có MSSV hiện tại, phân trang theo sự kiện, giữ chi tiết đã hủy và thứ tự chuyển trạng thái. TC-36/37 với HIS-01 và 11 sự kiện qua hai trang.
- Backend 310 test đạt trên PostgreSQL 15.20, coverage registrations 96%. Ruff check, format, mypy và 8 test scripts đạt. Chờ Auth thật, SCR-06 và review.

### AI-003 · CH-701 · Phạm Nhựt Anh · Codex

- UC-12, FR-33–35/37. Danh sách hiện tại, bộ lọc chính xác và thống kê toàn event. Hai test PostgreSQL/HTTP ROS-01 đạt cho TC-33/34/35/37. Chờ nối Auth, review và xác nhận SCR-10.

### AI-002 · CH-602 · Phạm Nhựt Anh · Codex

- UC-11, FR-29–31. Hủy theo cycle và rút Pending qua service và router. 9 ca nghiệp vụ và 1 ca HTTP đạt local. Auth và N2 dùng adapter test, chờ tích hợp và review.

- **Thành viên:** Hoàng Anh Quân
- **Công cụ/model:** Claude (Sonnet 5.5)
- **Mục đích:** Gỡ `DiscoveryPage` do PR #238 thêm trùng với `Discovery` của PR #236 (cùng là SCR-03). Trên `main` route `/` bị khai báo hai lần nên `Home` bị che; sau thay đổi `/` trở lại `Home` và SCR-03 chỉ còn `Discovery` ở `/events`.
- **Truy vết:** CH-504; UC-04; SCR-03; PR #236, PR #238
- **Nhánh/PR:** fix/CH-504-remove-duplicate-discovery
- **File chính thay đổi:** `front-end/src/events/DiscoveryPage.tsx` (xóa), `front-end/tests/DiscoveryPage.test.tsx` (xóa), `front-end/src/App.tsx`, `front-end/tests/App.test.tsx`
- **Agent tự kiểm:** `npm run format`, `lint`, `typecheck`, `test` đều pass (17 file, 98 test). Không còn tham chiếu tới `DiscoveryPage` trong `src` và `tests`.
- **⚠ LỆCH PA:** Không có.
- **Đề xuất issue mới:** Không.
- **Thành viên kiểm tra và chỉnh sửa:** Đã chạy lại các lệnh trên máy cá nhân (Node v24.19.0).

### AI-CH-105 · 2026-12-21 · UC-03 yêu cầu quyền Organizer · PA3 G-04

- **Thành viên:** Hoàng Anh Quân
- **Công cụ/model:** ChatGPT
- **Mục đích:** Triển khai giao diện để tài khoản Active chưa có quyền Organizer gửi yêu cầu trở thành Organizer. Bổ sung trang gửi yêu cầu, trường ghi chú tùy chọn, hiển thị trạng thái phản hồi và liên kết truy cập từ Header và Campus.
- **Truy vết:** PA2 FR-07, UC-03, AC-F01-7/8, BR-02/03/05; PA3 G-04, SCR-13; PA4 TC-07; GitHub #260.
- **Nhánh/PR:** `feat/uc-03-organizer-request`
- **File chính thay đổi:** `front-end/src/auth/OrganizerRequestPage.tsx`, `front-end/src/App.tsx`, `front-end/src/ui/Header.tsx`, `front-end/src/ui/Campus.tsx` và các test liên quan.
- **Agent tự kiểm:**
  - `npm run typecheck`, `npm run lint`, `npm run build` đều pass.
  - `npm test` → 25 test files passed, 132 tests passed.
  - Bổ sung test cho hiển thị form, gửi yêu cầu thành công, xử lý lỗi API và điều kiện hiển thị liên kết theo quyền.
  - Đã đối chiếu endpoint `POST /api/auth/organizer-requests` với backend. API trả về yêu cầu hiện tại nếu đã có request Pending, tránh tạo trùng.
  - Chưa làm / còn hạn chế: Backend chưa có endpoint để người gửi truy vấn lại trạng thái yêu cầu sau khi tải lại trang. Giao diện hiện chỉ hiển thị trạng thái nhận được sau khi gửi request.
- **⚠ LỆCH PA:** Chưa xác nhận có lệch so với baseline; cần đối chiếu khi review.
- **Đề xuất issue mới:** Bổ sung API cho người dùng xem trạng thái yêu cầu Organizer của chính mình.
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>
### AI-001 · #109 · Phạm Nhựt Anh · Codex

- Chia sẻ Tx khi Events hủy sự kiện. TC-106 và rollback N4 qua adapter PostgreSQL. Chờ Events nối repository thật và kiểm TC-71/89. Chờ thành viên rà soát.

### AI-122 · 2026-12-21 · CH-408 (#259) · PA5

- **Thành viên:** Hoàng Anh Quân (người điều khiển Agent)
- **Công cụ / model:** ChatGPT (GPT-6)
- **Mục đích:** Bổ sung chức năng gửi thông báo N8 cho Organizer ngay từ danh sách người đăng ký SCR-10. Tái sử dụng NoticeForm, giữ chức năng gửi thông báo tại trang Attendance và chỉ gửi đến người có trạng thái Registered.
- **Truy vết:** UC-15; FR-39; BR-11; AC-F06-2, AC-F06-11; SCR-10; TC-39; #259
- **Nhánh / PR:** `feat/CH-408-registrants-notice` / chưa mở PR
- **File chính thay đổi:** `front-end/src/notifications/NoticeForm.tsx`, `front-end/src/registrations/Registrants.tsx`, `front-end/tests/Notices.test.tsx`, `front-end/tests/Registrants.test.tsx`
- **Agent tự kiểm:**
  - Lệnh đã chạy: `npm run typecheck`, `npm run lint`, `npm run format:check`, `npm test`, `npm run build` đều đạt. Full test suite: 135 passed, 0 failed.
  - Bổ sung test kiểm tra endpoint và payload gửi thông báo, không gửi trước khi xác nhận, xử lý trường hợp không có người nhận và không hiển thị form khi event không có Registered participants.
  - Chưa làm / còn hạn chế: chưa kiểm tra thủ công giao diện ở 360/768/1280 px và thao tác bàn phím; chưa chụp ảnh trước/sau; chưa có PR và CI.
- ⚠ LỆCH PA: không có thay đổi API contract. Form được ẩn khi số người Registered bằng 0 để tránh gửi thông báo không có người nhận.
- **Đề xuất issue mới:** không có
- **Thành viên kiểm tra và chỉnh sửa:** <chờ thành viên điền>