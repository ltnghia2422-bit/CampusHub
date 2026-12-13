# CampusHub — Kế hoạch thực hiện giai đoạn code (bản làm lại từ đầu, chờ duyệt)

Ngày soạn: 2026-12-05. Nguồn: PA2, PA3, PA4 (bản đã viết trong `pa4/`), PA1 bản final trong repo, slide 00–09, repo GitHub và Jira thực tế (chỉ đọc).
Các file đi kèm: `01-danh-sach-issue.md` (≈70 issue, tiêu chí chấp nhận, phụ thuộc, truy vết) và `02-prompt-mau.md` (bộ prompt làm issue và theo dõi tiến độ).

> Quy ước nguồn: **[Slide n]** = có trong slide; **[PAx]** = lấy từ PA; **[Đề xuất]** = quy ước của nhóm, slide không nói. Chỗ khác slide được gom ở mục 0.

---

## 0. Điểm khác slide / lệch giữa các tài liệu (cần bạn xác nhận)

| # | Nội dung | Slide / PA nói gì | Kế hoạch này làm gì |
|---|---|---|---|
| D1 | Quy trình | Slide 00 và PA1: **Waterfall**, mỗi PA là một phase gate. Slide 02 giới thiệu Scrum/Kanban nhưng chỉ để học | Không dùng Scrum đầy đủ. Jira dùng bảng Kanban; "đợt" (batch) là mốc theo tuần, không gọi là Sprint. Nếu bạn muốn dùng Sprint của Jira thì chỉ như khung thời gian 1 tuần khớp họp tuần (slide 00) |
| D2 | Ước lượng | PA1 dùng PERT theo giờ; slide 03 có thêm story point (Agile) | Giữ **giờ** như PA1. Cỡ S/M/L trong file issue chỉ là gợi ý, nhóm chốt bằng PERT hoặc Planning Poker |
| D3 | Ngôn ngữ backend | Slide 09: nên ưu tiên ngôn ngữ **có kiểu tĩnh**; Python chỉ khuyến nghị cho code không production, "nên có type hints" | PA1/PA3 (ADR-001) đã chọn FastAPI/Python. Giữ nguyên, bù bằng type hints bắt buộc và `mypy` trong CI. Nên ghi vào mục "Deviations" của PA5 |
| D4 | Thư mục mã nguồn | PA1 viết code ở `/src`, CI ở `.github/workflows/ci.yml` | Repo thật dùng `back-end/` và `front-end/`. Giữ theo repo, ghi vào PA5 phần cấu trúc |
| D5 | Phân công F04/F05 | PA1 (WBS 1.5.3) giao **Sơn**; `Task_Asignment.md` giao **Nhựt Anh**; Sơn giữ core/models/auth | Dùng `Task_Asignment.md` (mới hơn). Cần Team Lead xác nhận để Jira khớp PA1 |
| D6 | MSSV khi đăng ký | PA2 FR-01/02: đăng ký công khai **không nhận MSSV**, chỉ Admin gán | `back-end/app/auth/readme.md` ghi "hỗ trợ gán MSSV khi đăng ký" → sai so với PA2. Issue CH-101 sửa theo PA2 |
| D7 | Đặc tả API | PA3 có component, class, 16 bảng, 14 màn hình nhưng **chưa có danh sách endpoint** | Thêm issue CH-011 viết hợp đồng API (OpenAPI) trước khi code; coi là phụ lục thiết kế, ghi vào PA5 |
| D8 | Màn hình cho tag và yêu cầu Organizer | PA2 có FR-52 (duyệt tag), UC-03 (xin quyền Organizer) nhưng PA3 không có màn hình riêng | Đề xuất: xin quyền Organizer ở trang hồ sơ `/me`; duyệt tag và yêu cầu Organizer là tab trong SCR-13 |
| D9 | Test | PA4: pytest+HTTPX, Playwright, k6, PostgreSQL thật (không SQLite) | Theo PA4. CI phải có service PostgreSQL |
| D10 | PA1/PA4/PA5 trong thư mục dự án | PA1, PA4 gốc, PA5 là **mẫu trống**; PA4 đã viết ở `pa4/`; PA1 final nằm trong repo (`docs/`) | PA5 = **TBD**, cập nhật sau; kế hoạch này chừa sẵn issue điền PA5 (CH-903/904) |
| D11 | Mốc thời gian | PA5 hạn cuối tuần 10, trình bày tuần 11 [Slide 00] nhưng chưa biết hôm nay là tuần mấy | Lịch dưới đây theo "đợt" tương đối. Cần bạn cho **ngày hạn PA5 thật** để gán ngày |

---

## 1. Cấu trúc ứng dụng

### 1.1 Sitemap (14 màn hình SCR-01…14 theo PA3 §6.1)

| Nhóm | Route (đề xuất) | Màn hình | UC | Ai vào được |
|---|---|---|---|---|
| Công khai | `/` | SCR-03 Khám phá sự kiện | UC-04 | Mọi người (A-01: không cần đăng nhập) |
| | `/events/:id` | SCR-04 Chi tiết sự kiện (đăng ký, hủy, follow) | UC-05, 10, 11, 23 | Mọi người xem; hành động cần đăng nhập |
| | `/login`, `/register` | SCR-01, SCR-02 | UC-02, UC-01 | Khách |
| Người dùng | `/events/:id/result` (hoặc modal) | SCR-05 Kết quả đăng ký/hủy | UC-10, 11 | Đã đăng nhập |
| | `/me/registrations` | SCR-06 Đăng ký của tôi | UC-13 | Student (có MSSV) |
| | `/notifications` + chuông trên header | SCR-07 Hộp thư | UC-14 | Đã đăng nhập |
| | `/me` | Hồ sơ + xin quyền Organizer (D8) | UC-03 | Đã đăng nhập |
| Organizer | `/organizer/events` | SCR-08 Sự kiện của tôi | UC-06–09, 21, 22 | Organizer |
| | `/organizer/events/new`, `/:id/edit` | SCR-09 Tạo/sửa (kèm đề xuất tag) | UC-06–08 | Organizer, chủ sự kiện |
| | `/organizer/events/:id/registrants` | SCR-10 Danh sách người đăng ký, gửi tin | UC-12, 15 | Organizer, chủ sự kiện |
| Admin | `/admin/reviews` | SCR-11 Hàng đợi duyệt | UC-18 | Admin |
| | `/admin/reviews/:id` | SCR-12 Chi tiết duyệt (duyệt/từ chối + ghi chú) | UC-18 | Admin |
| | `/admin/accounts` | SCR-13 Tài khoản, MSSV, yêu cầu Organizer, duyệt tag (D8) | UC-03, 19 | Admin |
| | `/admin/notices` | SCR-14 Thông báo hệ thống | UC-16 | Admin |

Phân quyền giao diện: Visitor → User (không MSSV) → Student (có MSSV) → Organizer (quyền cộng thêm) → Admin [PA2 BR-03]. Route guard theo quyền, nhưng **backend luôn kiểm tra lại** (FR-06, NFR-03).

### 1.2 Kiến trúc [PA3 §3, ADR-001…005]
- 3 container: Web (React 18/Vite/TS/Tailwind → Vercel), API (FastAPI/Pydantic/SQLAlchemy → Render), PostgreSQL 15 (Neon).
- Backend là **modular monolith phân lớp** (ADR-004; phù hợp slide 06 về kiến trúc phân lớp): router → service → repository (CMP-07). Mỗi module ánh xạ một component PA3:

| Thư mục `back-end/app/` | Component PA3 | Phạm vi |
|---|---|---|
| `core/`, `models/` | CMP-07 | Cấu hình, DB session, giao dịch dùng chung, Clock, 16 bảng |
| `auth/` | CMP-02 | F01, quản lý tài khoản của F07 |
| `events/` | CMP-03 | F02, F03, duyệt F07, tag |
| `registrations/` | CMP-04, CMP-06 | F04, F05, PriorityReleaseTask |
| `notifications/` | CMP-05 | F06, follow |

- Nguyên tắc quyết định: khóa dòng sự kiện (`SELECT … FOR UPDATE`) cho mọi thay đổi sức chứa (ADR-002); thông báo ghi **trong cùng giao dịch** nghiệp vụ; giờ server `Asia/Ho_Chi_Minh` qua `Clock` có thể giả lập để test; tác vụ giải phóng chỗ `S−72h` chạy khi khởi động và qua webhook 5 phút (ADR-005).

### 1.3 Cấu trúc thư mục repo (mở rộng từ khung hiện có)
```
.
├── back-end/
│   ├── app/{core,models,auth,events,registrations,notifications}/   # mỗi module: router.py schemas.py service.py repository.py [dependencies.py]
│   ├── app/main.py
│   ├── alembic/                  # migration (slide 07: schema quản lý bằng migration trong Git)
│   ├── tests/{unit,integration}/ # pytest + HTTPX [PA4]
│   ├── pyproject.toml            # ruff, mypy, pytest
│   └── .env.example
├── front-end/
│   ├── src/{ui,auth,events,registrations,notifications,admin}/  + src/api/ (client), src/routes/
│   └── tests/                    # Vitest
├── e2e/                          # Playwright
├── perf/                         # k6 (P01–P08)
├── docs/{PA1..PA3, design/api-contract.md, design/adr, ai-usage/AI-LOG.md, management/weekly/}
├── .github/{workflows/{ci.yml,release-task.yml}, ISSUE_TEMPLATE/, pull_request_template.md}
└── docker-compose.yml
```
`docs/management/weekly/` là chỗ bắt buộc nộp báo cáo tuần [Slide 00]. `docs/ai-usage/` để ghi AI log [Slide 00: bắt buộc ghi công cụ, mục đích, sửa gì].

### 1.4 Thứ tự xây (đường găng)
`core + models (006, 007)` → `auth dependencies (103)` → `tạo/gửi duyệt sự kiện (203–205)` → `Admin duyệt (302)` → `khám phá (501)` → `đăng ký (601)` → `giải phóng chỗ (603)` → `test tổng hợp (E8)` → `deploy (E9)`. Frontend chạy song song dựa vào hợp đồng API (CH-011) và dữ liệu giả. Slide 03 (CPM): làm sớm các việc trên đường găng, việc ngoài đường găng làm song song.

---

## 2. Chia việc trên GitHub

Repo: `ltnghia2422-bit/CampusHub` (công khai, chủ là Team Lead; hiện chỉ có 1 commit `v0.1` với khung thư mục và readme). Issues, label và milestone hiện **chưa đọc được** (phiên này chỉ có quyền đọc git) nên giả định repo trống. [Đề xuất toàn bộ mục 2 vì slide chỉ nói "dùng board như GitHub Projects/Jira" (slide 03).]

### 2.1 Milestone = đợt làm việc (waterfall: mỗi đợt kết thúc bằng bản chạy được)
| Milestone | Nội dung | Điều kiện xong |
|---|---|---|
| M0 Nền tảng | skeleton, CI, DB migration, hợp đồng API, app shell | CI xanh trên `main`, `docker compose up` chạy cả hai phía, migration tạo đủ 16 bảng |
| M1 Danh tính + lát cắt đầu | F01, NotificationService lõi, F03 tạo/gửi duyệt, F07 duyệt | Organizer tạo sự kiện → Admin duyệt → trạng thái Published (qua API + UI) |
| M2 Khám phá + đăng ký | F02, F04 (đăng ký/hủy), F05 | Student thấy và đăng ký sự kiện, chống đăng ký trùng và vượt chỗ |
| M3 Thông báo + vòng đời | F06 còn lại, giải phóng chỗ S−72h, hủy sự kiện, revision | Mọi mã thông báo N1–N9 có thể kích hoạt; PriorityReleaseTask chạy được |
| M4 Chất lượng | test tích hợp/đồng thời/E2E/hiệu năng, static analysis, a11y, bảo mật | Đạt tiêu chí thoát PA4: 100% TC Must chạy, ≥90% pass, 0 lỗi Critical/High mở |
| M5 Triển khai + PA5 | deploy cloud, seed demo, báo cáo PA5, video, tag `v1.0.0` | Demo chạy trên URL cloud |

### 2.2 Epic (nhãn `epic:`)
`epic:E0-nen-tang`, `epic:F01`, `epic:F02`, `epic:F03`, `epic:F04`, `epic:F05`, `epic:F06`, `epic:F07`, `epic:E8-chat-luong`, `epic:E9-trien-khai`. Mỗi epic là một issue cha liệt kê checklist issue con (GitHub task list), đồng thời là Epic trong Jira.

### 2.3 Nhãn
- Loại: `type:feature`, `type:task`, `type:defect`, `type:test`, `type:docs`, `type:chore`.
- Khu vực: `area:backend`, `area:frontend`, `area:db`, `area:ci`, `area:docs`.
- Ưu tiên theo MoSCoW của PA1/PA2: `prio:must`, `prio:should`, `prio:could`. Chỉ Must bắt buộc xong ở PA5 [PA1 template].
- Trạng thái đặc biệt: `blocked`, `needs-design-change` (khi phát hiện lệch PA).
- Truy vết (FR, UC, SCR, TC) **ghi trong thân issue**, không làm nhãn (quá nhiều nhãn khó dùng).

### 2.4 Mẫu issue (thân issue)
```
Tóm tắt / Epic / Milestone / Jira: SCRUM-xx
Truy vết: FR-.. | UC-.. | SCR-.. | BR/NFR-.. | PA3: CMP-../Cxx | Test: TC-..
Tiêu chí chấp nhận (checkbox, kiểm chứng được)
Phụ thuộc: #..  (phải xong trước)
Ngoài phạm vi
Definition of Done: xem 4.3
```
Mẫu có sẵn ở `workflow-agent/repo-kit/.github/` có thể tái dùng làm điểm xuất phát (không bắt buộc).

### 2.5 Quy ước nhánh/commit/PR [Đề xuất; PA1 chỉ yêu cầu `main` được bảo vệ, PR phải có peer review, CI chạy trên mỗi PR]
- `main` bảo vệ: cấm push trực tiếp, cần ≥1 review (không tự duyệt PR của mình), CI phải xanh.
- Nhánh: `feat|fix|test|docs|chore/SCRUM-<số>-<mô-tả-ngắn>`.
- Commit: `SCRUM-<số> <động từ> <nội dung>` (Conventional Commits tùy chọn).
- PR: tiêu đề `[SCRUM-<số>] <tiêu đề>`, thân có `Closes #<issue>`, danh sách FR/UC đã đáp ứng, ảnh chụp UI nếu có, mục "Dùng AI" (khớp AI-LOG).
- Squash merge. Mỗi PR một issue, nhỏ (slide 08: review nhẹ, liên tục, thay đổi nhỏ).

---

## 3. Cấu trúc Jira

Hiện trạng đã đọc: site `campushub.atlassian.net`, project **SCRUM** (tên "07", loại team-managed). Có 41 issue, toàn bộ là việc viết tài liệu PA1–PA3 (Task/Story/Subtask), trạng thái quan sát được chỉ `To Do` và `Done`, chưa có Epic. Chưa kiểm tra bảng/sprint/workflow chi tiết (cần bạn xác nhận hoặc mở Project settings). Việc trước đó đã chốt trong PA1 [PA1 WBS]: mỗi gói việc cấp 3 ↔ 1 Jira task, có ngày hạn, chủ duy nhất, cổng review nội bộ 48 giờ trước hạn.

### 3.1 Đề xuất (giữ project SCRUM, không tạo project mới)
| Mục | Thiết lập |
|---|---|
| Epic | Mỗi epic ở 2.2 (10 epic) + 2 epic tài liệu `PA4 Test`, `PA5 Report` |
| Issue type | `Task` cho mọi việc code (1:1 với GitHub issue); `Bug` cho lỗi từ kiểm thử (có trường liên kết TC-xx); `Subtask` chỉ khi một task cần chia người |
| Workflow | `To Do → In Progress → In Review → Testing → Done` (+ cờ `Blocked`). `In Review` = PR đã mở; `Testing` = đã merge, đang chạy test/nghiệm thu theo TC; `Done` = đạt DoD |
| Phiên bản (Fix version) | M0…M5 như 2.1 |
| Thành phần (Component) | back-end, front-end, db, ci, docs |
| Trường dùng | Assignee (một chủ), Original estimate (giờ), Due date, Labels `FR-xx`/`UC-xx` (tùy chọn), Link GitHub |
| Đợt/tuần | Nếu bật Sprint: đặt tên `Tuần N`, dài 1 tuần, khớp họp tuần (D1). Nếu không: dùng bộ lọc `fixVersion` + `due` |
| Bảng | Một board Kanban, hàng ngang (swimlane) theo Assignee, lọc nhanh `Blocked`, `Do tôi` |

### 3.2 Liên kết Jira ↔ GitHub
1. Mỗi GitHub issue có Jira key trong thân (`Jira: SCRUM-xx`); mỗi Jira task có link tới GitHub issue ở mô tả.
2. Branch/commit/PR chứa `SCRUM-xx` → nếu cài app **GitHub for Jira**, Jira tự hiển thị nhánh/PR/commit và có thể tự chuyển trạng thái (mở PR → In Review, merge → Testing). Chưa kiểm tra app đã cài chưa; nếu chưa thì chuyển trạng thái thủ công hoặc nhờ Claude qua prompt P4.
3. Nguồn sự thật: **Jira** cho trạng thái/hạn/giờ (báo cáo tuần), **GitHub** cho mã và thảo luận kỹ thuật. Không sao chép bình luận qua lại.
4. Lỗi (defect): tạo GitHub issue `type:defect` + Jira `Bug`, ghi TC-xx, mức nghiêm trọng theo bảng PA4 (Critical/High/Medium/Low).

### 3.3 Quy trình báo cáo tuần [Slide 00]
Họp tuần, mỗi người trả lời 3 câu (đã làm, sẽ làm, vướng mắc/rủi ro); team lead lưu `docs/management/weekly/Wnn-status.md` (tuần 2–10). Prompt P5 dựng bản nháp từ Jira + GitHub.

---

## 4. Quy trình làm việc và theo dõi tiến độ

### 4.1 Vòng đời một issue
`Ready` (đủ AC, phụ thuộc xong) → nhận việc, tạo nhánh → code + test cùng lúc → mở PR (CI chạy) → peer review → merge → chạy TC liên quan (Testing) → Done. Đo bằng Jira.

### 4.2 Nhịp theo dõi
| Khi nào | Việc | Dùng prompt |
|---|---|---|
| Mỗi khi làm 1 issue | Đọc issue + PA, làm, PR | P1, P2 |
| Cuối buổi làm | Cập nhật trạng thái, ghi AI-LOG | P4, P9 |
| Họp tuần | Báo cáo tuần, rủi ro, điều chỉnh kế hoạch | P5, P6 |
| Cuối mỗi milestone | Kiểm tra điều kiện xong, ma trận phủ FR | P3, P7 |
| Phát hiện lệch PA | Đề xuất thay đổi baseline [PA1: cần phân tích tác động + biểu quyết đa số + PR vào `/docs/`] | P6 |

### 4.3 Definition of Done (mọi issue) [Slide 02: Increment gắn với DoD; slide 08: PR + CI + static analysis; slide 00: AI log]
- [ ] Mọi tiêu chí chấp nhận đạt, có bằng chứng (test hoặc ảnh chụp).
- [ ] Có unit test (pytest/Vitest) cho nhánh nghiệp vụ chính; test liên quan TC-xx của PA4 nếu đã có.
- [ ] `ruff`, `mypy`, `eslint`, `tsc` sạch; CI xanh.
- [ ] ≥1 reviewer khác duyệt PR.
- [ ] Không vi phạm PA2/PA3; nếu lệch thì ghi rõ trong PR và gắn `needs-design-change`.
- [ ] Checklist bảo mật liên quan (slide 09, OWASP Top 10: kiểm soát truy cập, injection, xác thực).
- [ ] Ghi AI-LOG (công cụ, mục đích, bạn đã sửa gì) và bạn giải thích được từng dòng nộp [Slide 00].

### 4.4 Chỉ số theo dõi
- % issue Done theo epic và milestone; giờ còn lại so với kế hoạch (burndown, slide 02).
- Ma trận phủ: FR → issue → PR → TC → trạng thái (đủ 100% FR Must).
- Số PR đã review, số lỗi mở theo mức nghiêm trọng (để điền PA5).
- Rủi ro đang mở (slide 03: nhận diện, phân tích, lập kế hoạch, theo dõi).

### 4.5 Rủi ro nổi bật cho giai đoạn code
| Rủi ro | Giảm thiểu |
|---|---|
| Một người làm 14 màn hình (Quân) | Backend dev nhận thêm màn hình của tính năng mình (cần Team Lead duyệt, câu hỏi Q4) |
| Thời gian còn ngắn | Làm lát cắt dọc trước; danh sách cắt giảm ở cuối `01-danh-sach-issue.md` |
| Đồng thời/chỗ cuối | Test đồng thời sớm (CH-801), không để cuối |
| Render free ngủ đông làm tác vụ S−72h trễ | ADR-005 (khởi động + cron 5 phút); ghi nhận độ trễ khi test (PA4 B06) |
| Lệch PA khi code | Prompt P3/P6; không tự sửa PA, đề xuất qua quy trình thay đổi baseline |

---

## Quyết định đã chốt (2026-12-05, Truong Son giao Claude quyết)

| # | Quyết định | Lý do |
|---|---|---|
| Q1 | Lịch theo "đợt" tương đối; khi biết hạn PA5 thật thì gán ngày bằng cách lùi từ hạn đó (M5 xong trước hạn ≥48 giờ theo cổng review của PA1) | Chưa có ngày hạn trong tài liệu; không đoán ngày |
| Q2 | Jira mirror 1:1 mọi GitHub issue | Khớp PA1 (1 gói việc = 1 Jira task) và cần cho báo cáo tuần |
| Q3 | Không dùng Sprint; Kanban + Fix version M0–M5 | Khớp Waterfall của slide 00 và PA1 |
| Q4 | Backend dev nhận thêm màn hình của tính năng mình, Quân giữ shell/UI chung và đánh giá cuối. Cần Team Lead đồng ý | 1 người 14 màn hình là nút thắt |
| Q5 | Tạo issue/Jira chỉ sau khi bạn nhắn "tạo"; repo của Team Lead nên do Team Lead cấp quyền hoặc tự chạy prompt P10 | Repo thuộc người khác, 70 issue công khai khó thu hồi |
| Q6 | F04/F05 theo `Task_Asignment.md` (Nhựt Anh); Team Lead cập nhật PA1 hoặc ghi trong báo cáo tuần | Bản mới hơn, khớp thư mục `registrations/` |

## 5. Bước tiếp theo
Sau khi bạn nhắn "tạo": (1) tạo nhãn/milestone/issue trên GitHub, (2) tạo Epic/Task trên Jira, (3) bật bảng và quy tắc. Chưa tạo gì.
