# Báo cáo PA5 — Mục 2: Implementation & Bộ bằng chứng bàn giao (Ngô Trung Nghĩa)

> **Cập nhật đối chiếu trực tiếp từ `main` (`bd07202`) ngày 20/12/2026.**  
> Các mục dưới đây khớp 1:1 với cấu trúc yêu cầu của **Tab 1: Phân công PA5 (bắt buộc)** trên [CampusHub_Tasks](https://docs.google.com/document/d/1FHXI7-JopItlQa34YWyG2iPjhVNi1hykzgqV6GTBxwY/edit?tab=t.0#heading=h.utx7v571nfet) để bạn và Nguyễn Trường Sơn ghép thẳng vào báo cáo PA5.

---

## 2. Implementation (Báo cáo cài đặt & mã nguồn)

### 2.1 Source Code and Structure (Mã nguồn & Cấu trúc thư mục)

- **Repository GitHub:** https://github.com/ltnghia2422-bit/CampusHub
- **Release tag chính thức:** `v1.0.0` *(sẽ gắn tag trên `main` ngay khi đóng gói phát hành cuối cùng ở M5)*
- **Baseline commit đang kiểm chứng:** `bd07202` (`Merge pull request #156`) — [CI run #50499213934 (pass)](https://github.com/ltnghia2422-bit/CampusHub/actions/runs/50499213934) · [CodeQL run #50499213941 (pass)](https://github.com/ltnghia2422-bit/CampusHub/actions/runs/50499213941)

#### Cây thư mục mã nguồn thực tế & ánh xạ sang kiến trúc PA3 (C4 / Layered Modular Monolith)

```text
CampusHub/
├── .github/workflows/
│   ├── ci.yml                     # Pipeline CI (backend, frontend, checks)
│   └── release-tick.yml           # Cron webhook 5 phút cho PriorityReleaseTask (ADR-005)
├── back-end/
│   ├── alembic/versions/
│   │   ├── 0001_identity_tables.py       # 5 bảng danh tính (PA3 §5.2.2–5.2.6)
│   │   ├── 0002_event_tables.py          # 6 bảng sự kiện & duyệt (PA3 §5.2.7–5.2.12)
│   │   ├── 0003_participation_tables.py  # 5 bảng tham gia & thông báo (PA3 §5.2.13–5.2.17)
│   │   └── 0004_attendance.py            # Mở rộng F08-B (attended_at, attended_by)
│   ├── app/
│   │   ├── main.py                # Composition root & lifespan hook (CMP-01)
│   │   ├── seed.py                # Seed idempotent: Admin, 10 tag mặc định, MSSV mẫu
│   │   ├── core/                  # CMP-07: config, database, store (Tx), clock, errors, passwords, tokens
│   │   ├── models/                # CMP-07: ORM 16 bảng + CHECK/UNIQUE/partial index
│   │   ├── auth/                  # CMP-02: F01 (register/login/logout/me, MSSV, organizer requests, admin lists)
│   │   ├── events/                # CMP-03: F02/F03 events & tags + F07 admin reviews (reviews.py, review_router.py, review_schemas.py)
│   │   ├── registrations/         # CMP-04 & CMP-06: F04/F05 + PriorityReleaseTask + F08 (attendance.py, statistics.py)
│   │   └── notifications/         # CMP-05: F06 transactional record_outcome, inbox/read, N8/N9, follow + N7 helper
│   └── tests/{unit,integration}/  # Bộ kiểm thử pytest + HTTPX trên PostgreSQL 15 thật
├── front-end/
│   ├── src/
│   │   ├── api/                   # Shared HTTP client (apiFetch, Bearer token storage)
│   │   ├── auth/                  # SCR-01, SCR-02, quản lý phiên
│   │   ├── events/                # SCR-03, SCR-04, SCR-08, SCR-09
│   │   ├── registrations/         # SCR-05, SCR-06, SCR-10 + F08 (Attendance.tsx, Statistics.tsx)
│   │   ├── notifications/         # SCR-07, Follow/Email Preferences
│   │   ├── admin/                 # SCR-11..14
│   │   └── ui/                    # Shared UI primitives
│   └── tests/                     # Bộ kiểm thử Vitest + Testing Library
├── scripts/                       # check_pr.py, status.py, trace.py, release_tick.py + unittest
├── docker-compose.yml             # PostgreSQL 15 cục bộ
├── .env.example                   # Mẫu biến môi trường (không commit secret)
└── readme.md                      # Hướng dẫn cài đặt, migration, seed & chạy hệ thống
```

| Thành phần PA3 | Ánh xạ trong mã nguồn | Vai trò chính |
|---|---|---|
| **C1 — Web Application** | `front-end/src/` | SPA React 18 + TypeScript + Tailwind CSS gọi API qua `src/api/client.ts` |
| **CMP-01 — API Gateway / HTTP Layer** | `back-end/app/main.py` & `*/router.py`, `*/schemas.py` | Validate Pydantic (`camelCase`, `extra="forbid"`), xử lý lỗi chuẩn, dependency injection |
| **CMP-02 — Identity & Auth** | `back-end/app/auth/` | Đăng ký, đăng nhập JWT ≤ 60 phút, đăng xuất thu hồi server-side, kiểm quyền lại mỗi request (`ADR-003`) |
| **CMP-03 — Event & Review Management** | `back-end/app/events/` | Khám phá sự kiện, vòng đời Draft/Pending/Published/Cancelled, tag, hàng đợi & quyết định duyệt F07 |
| **CMP-04 — Registration & Participant** | `back-end/app/registrations/{service,repository,router}.py` | Đăng ký/hủy khóa dòng sự kiện (`FOR UPDATE`, `ADR-002`), MSSV ưu tiên tức thì vs Pending FIFO, danh sách tham gia |
| **CMP-05 — Notification & Follow** | `back-end/app/notifications/` | `NotificationService.record_outcome` ghi cùng giao dịch `Tx` (`outcome_key` idempotent), hộp thư, N8/N9 (`Idempotency-Key`), follow N7 |
| **CMP-06 — Priority Release Scheduler** | `back-end/app/registrations/router.py` + `scripts/release_tick.py` + `.github/workflows/release-tick.yml` | Khôi phục khi khởi động lifespan + endpoint nội bộ có secret + cron 5 phút (`ADR-005`) |
| **CMP-07 — Core & Persistence** | `back-end/app/core/`, `back-end/app/models/`, `back-end/alembic/` | `Clock` múi giờ `Asia/Ho_Chi_Minh`, `SQLAlchemyStore`/`Tx`, 16 bảng PostgreSQL 15 + migration |

- **Kiểm tra tài liệu khởi chạy (`readme.md` & `.env.example`):** Đã có đủ hướng dẫn dựng PostgreSQL 15 bằng `docker compose up -d db`, tạo `campushub_test`, nạp `.env.example`, chạy `alembic upgrade head`, chạy `python -m app.seed` (seed idempotent 10 tag mặc định, Admin đầu tiên và MSSV mẫu nếu cấu hình `SEED_*`), khởi chạy `uvicorn app.main:app --reload` và `npm ci && npm run dev`.

---

### 2.2 Feature Status (Trạng thái tính năng F01–F12, UC-01–UC-23 & SCR-01–SCR-14)

> **Cập nhật sau PR `#261` và `#262` (`main` `19d56bb`, ngày 22/12/2026 10:25–10:26 UTC+7).**  
> **Mốc thời gian:** Tại hạn `21/12` (`55c020f`, sau PR `#253`): **21/23 UC** đã triển khai (còn `UC-03`, `UC-15`). Sau hạn, ngày `22/12 10:25–10:26` (`19d56bb`), PR `#261` (`UC-03`) và `#262` (`UC-15`) đã merge (cách tính mốc tiến độ chờ Lead `@ltnghia2422-bit` xác nhận).  
> **Phân biệt rõ:** **Implemented** = đã có đầy đủ mã Backend + Frontend trên `main`; **PA4 Acceptance** = vẫn đang chờ chốt RC và đối chiếu nghiệm thu chính thức theo PA4 §4.2 (không dùng "done/accepted" cho toàn bộ khi chưa có xác nhận của Lead).  
> Tổng hợp trên `main` (`19d56bb`): **23/23 UC có Backend API**, **23/23 UC đã triển khai (full-stack)**, **14/14 màn hình PA3 (`SCR-01`–`SCR-14`) đã có route trên `main`**.

| Nhóm | Ưu tiên (PA2) | Use Cases | Trạng thái triển khai (`main` `19d56bb`) | Nghiệm thu PA4 | Ghi chú / Truy vết PR |
|---|---|---|---|---|---|
| **F01 — Authentication & Identity** | Must | UC-01, UC-02, UC-03, UC-20 | **Implemented (BE + FE)** | Pending RC | BE (`#145–#151`, `#148`), FE `SCR-01/02/13` và trang tự xin quyền Organizer `/organizer/request` (`#261`, merge `22/12 10:25`) |
| **F02 — Event Discovery** | Must | UC-04, UC-05 | **Implemented (BE + FE)** | Pending RC | BE Events + FE `SCR-03` (`/events`), `SCR-04` (`/events/:eventId`) đã merge (`#238`, `#243`, `#245`) |
| **F03 — Event Management & Tags** | Must | UC-06, UC-07, UC-08, UC-09, UC-21, UC-22 | **Implemented (BE + FE)** | Pending RC | BE Events + FE `SCR-08` (`#241`), `SCR-09` (`#242`), Tags tab ở `SCR-13` |
| **F04 — Event Registration & Release** | Must | UC-10, UC-11 | **Implemented (BE + FE + Scheduler local)** | Pending RC | `SCR-04/05` (`#144`, `#154`, `#156`, `#158`, `#207`); cron 5 phút trên GitHub Actions vẫn tắt theo phạm vi demo local (`#53`, `#67`) |
| **F05 — Participant Management** | Must | UC-12, UC-13 | **Implemented (BE + FE)** | Pending RC | `SCR-06` (`/registrations`) và `SCR-10` (`/organizer/events/:eventId/registrants`, `#251`, `#253`) đã merge |
| **F06 — Notifications & Follow** | Must | UC-14, UC-15, UC-16, UC-17, UC-23 | **Implemented (BE + FE)** | Pending RC | `SCR-07` (`#240`), `SCR-14` (`#244`), Follow trên `SCR-04`, và `NoticeForm` (`N8`) đã tích hợp trực tiếp trên `SCR-10` (`#262`, merge `22/12 10:26`) |
| **F07 — Admin Review & Moderation** | Must | UC-18, UC-19 | **Implemented (BE + FE)** | Pending RC | `SCR-11` (`#249`), `SCR-12` (`#250`, `#253`), `SCR-13` (`#149–#151`, `#170`) đã merge |
| **F08 — Statistics & Attendance** | Could | *(ngoài UC-01..23)* | **Implemented (mở rộng sau MVP)** | Ngoài PA4 gốc | F08-A thống kê (`#128`) & F08-B điểm danh (`#129`, migration `0004_attendance`) + FE client (`#155`) |
| **F09 — Personal To-Do & DRL** | Could | *(ngoài UC-01..23)* | **F09-A Implemented · F09-B Deferred** | Ngoài PA4 gốc | F09-A To-Do (`#183`, `#208`, CR `#180`, migration `0006_student_todos`); F09-B (DRL cổng trường) hoãn theo D07 |
| **F10 — Volunteer Recruitment** | Could | *(ngoài UC-01..23)* | **Not done — Deferred under D07** | — | Loại khỏi phạm vi MVP theo quyết định D07 |
| **F11 — Multi-Platform Sharing** | Could | *(ngoài UC-01..23)* | **Not done — Deferred under D07** | — | Loại khỏi phạm vi MVP theo quyết định D07 |
| **F01-EXT — Login Lockout** | Could | *(mở rộng F01)* | **Implemented (CR `#180`)** | Ngoài PA4 gốc | Khóa 15 phút sau 5 lần sai (`429`, `#209`, migration `0008_login_lockout`) |
| **F06-EXT (FR-44 / N11) — Email Copy** | Could | *(mở rộng F06)* | **Partial (chưa kiểm chứng gửi thật)** | Chưa nghiệm thu | Đã merge (`#193`, CR `#191`, migration `0005_email_notifications`); mặc định `EMAIL_ENABLED=false`, chưa cấu hình SMTP/Resend thật |
| **F12-A/B — Feedback & Q&A** | Could | *(mở rộng sau MVP)* | **Partial (chỉ có BE API)** | Ngoài PA4 gốc | BE API đã merge (`#200`, migration `0007`); chưa có giao diện Frontend |

#### Chi tiết 23 Use Cases (`UC-01`–`UC-23`, theo tiêu đề PA2 §7)

| Mã UC | Tên Use Case (PA2 §7) | Tính năng | Trạng thái triển khai (`main` `19d56bb`) | Màn hình / Ghi chú PR |
|---|---|---|---|---|
| **UC-01** | Register User Account | F01 | **Implemented** | `SCR-02` (`/register`), BE `#145` |
| **UC-02** | Log In | F01 | **Implemented** | `SCR-01` (`/login`), BE `#146` |
| **UC-03** | Manage MSSV and Organizer Permissions | F01 | **Implemented (post-deadline `22/12`)** | Admin duyệt ở `SCR-13` (`/admin/accounts`); trang tự xin quyền `/organizer/request` (`#261`, merge `22/12 10:25`) |
| **UC-04** | Browse, Search and Filter Events | F02 | **Implemented** | `SCR-03` (`/events`), PR `#238`, `#243`, `#245` |
| **UC-05** | View Event Details | F02 | **Implemented** | `SCR-04` (`/events/:eventId`), PR `#243` |
| **UC-06** | Create Event | F03 | **Implemented** | `SCR-09` (`/organizer/events/new`), PR `#242` |
| **UC-07** | Edit Event | F03 | **Implemented** | `SCR-09` (`/organizer/events/:eventId/edit`), PR `#242` |
| **UC-08** | Submit Event for Approval | F03 | **Implemented** | `SCR-08` (`/organizer/events`), PR `#241` |
| **UC-09** | Cancel Event | F03 | **Implemented** | `SCR-08` (`/organizer/events`), PR `#241` |
| **UC-10** | Register for Event | F04 | **Implemented (scheduler cron tắt ở local)** | `SCR-04`/`SCR-05`; `PriorityReleaseTask` startup + webhook `#154`, `#156`, `#158`, `#207`; cron 5 phút chưa bật (`#67`) |
| **UC-11** | Cancel Registration | F04 | **Implemented** | `SCR-04`/`SCR-05`/`SCR-06` (`cycle_no` / `expectedCycle`) |
| **UC-12** | View Registrant List | F05 | **Implemented** | `SCR-10` (`/organizer/events/:eventId/registrants`), PR `#251`, `#253` |
| **UC-13** | View My Registrations | F05 | **Implemented** | `SCR-06` (`/registrations`), PR `#235`, `#243`, `#248` |
| **UC-14** | View Notifications | F06 | **Implemented** | `SCR-07` (`/notifications`), PR `#240` |
| **UC-15** | Send Notification to Participants | F06 | **Implemented (post-deadline `22/12`)** | `NoticeForm` (`N8`) đã tích hợp trực tiếp trên `SCR-10` (`/organizer/events/:eventId/registrants`, `#262`, merge `22/12 10:26`) |
| **UC-16** | Publish Admin Notice | F06 | **Implemented** | `SCR-14` (`/admin/notices`), BE `#159`, FE PR `#244` |
| **UC-17** | Generate Automatic Notification | F06 | **Implemented** | `NotificationService.record_outcome` cùng `Tx` (`#158`, `N1–N7`) |
| **UC-18** | Review and Decide on Event | F07 | **Implemented** | `SCR-11` (`/admin/reviews`, `#249`) & `SCR-12` (`/admin/reviews/:reviewId`, `#250`, `#253`) |
| **UC-19** | View Registered Accounts | F07 | **Implemented** | `SCR-13` (`/admin/accounts`), BE `#151` |
| **UC-20** | Log Out | F01 | **Implemented** | Header `Log Out`, thu hồi JWT server-side (`#147`) |
| **UC-21** | Delete Draft Event | F03 | **Implemented** | `SCR-08` (`/organizer/events`), PR `#241` |
| **UC-22** | View My Events | F03 | **Implemented** | `SCR-08` (`/organizer/events`), PR `#241` |
| **UC-23** | Follow or Unfollow Organizer | F06 | **Implemented** | `FollowButton` trên `SCR-04` + phát `N7` lần đăng đầu (`#159`, `#170`) |

#### Trạng thái 14 màn hình PA3 (`SCR-01`–`SCR-14`) trên `main` (`19d56bb`)

| Mã màn hình | Tên màn hình | Route trên `App.tsx` | Component chính | Trạng thái trên `main` |
|---|---|---|---|---|
| **SCR-01** | Login | `/login` | `auth/LoginPage.tsx` | **Merged** |
| **SCR-02** | Register | `/register` | `auth/RegisterPage.tsx` | **Merged** |
| **SCR-03** | Event Discovery | `/events` *(Home `/`)* | `events/Discovery.tsx` | **Merged** (`#238`, `#243`, `#245`) |
| **SCR-04** | Event Detail | `/events/:eventId` | `events/EventDetailPage.tsx` | **Merged** (Registration, Follow, Save to To-Do) |
| **SCR-05** | Registration Result | `/events/:eventId/result` | `registrations/RegistrationResultPage.tsx` | **Merged** |
| **SCR-06** | My Registrations | `/registrations` | `registrations/MyRegistrations.tsx` | **Merged** (`#243`, `#248`) |
| **SCR-07** | Notifications Inbox | `/notifications` | `notifications/Inbox.tsx` | **Merged** (`#240`) |
| **SCR-08** | Organizer Dashboard | `/organizer/events` | `events/OrganizerEvents.tsx` | **Merged** (`#241`) |
| **SCR-09** | Create / Edit Event | `/organizer/events/new`, `/:eventId/edit` | `events/EventEditor.tsx` | **Merged** (`#242`) |
| **SCR-10** | Registrant List | `/organizer/events/:eventId/registrants` | `registrations/Registrants.tsx` | **Merged (`#251`, `#253`, `#262`)** · đã gắn `NoticeForm` (`N8`, `22/12`) |
| **SCR-11** | Admin Review Queue | `/admin/reviews` | `admin/ReviewQueue.tsx` | **Merged (`#249`)** |
| **SCR-12** | Admin Review Detail | `/admin/reviews/:reviewId` | `admin/ReviewDetail.tsx` | **Merged (`#250`, `#253`)** |
| **SCR-13** | Admin Accounts / Requests / Tags | `/admin/accounts` *(+ `/organizer/request`)* | `admin/AdminPage.tsx`, `auth/OrganizerRequestPage.tsx` | **Merged (`#261`, `22/12`)** · đủ UI tự xin quyền và duyệt Organizer |
| **SCR-14** | Admin System Notices | `/admin/notices` | `admin/AdminPage.tsx` (`NoticesTab`) | **Merged (`#244`)** |

> *Màn hình mở rộng ngoài `SCR-01`–`SCR-14`:* `/organizer/stats` & `/organizer/events/:eventId/stats` (F08-A), `/organizer/events/:eventId/attendance` (F08-B + đang giữ tạm `NoticeForm` `N8`), `/student/todos` (F09-A), `/settings/notifications` (F06-EXT).

> *Lưu ý lịch sử:* Các mục `§2.1`, `§2.3`, `§2.4` và Phụ lục A–C phía trên/dưới phản ánh snapshot ngày 20/12/2026 (`bd07202`) và cần đồng bộ số liệu PR/coverage mới nhất khi chốt bản PA5 cuối cùng.

---

### 2.3 Coding Standards and Code Review (Quy chuẩn code & Review)

- **Quy chuẩn mã nguồn & kiến trúc:**
  - **Backend (Python 3.12+):** `Ruff` (lint + formatter theo PEP 8, độ dài dòng 100, quy tắc `E/F/I/B/UP/S/SIM`), `mypy` chế độ `strict` (`back-end/pyproject.toml`), bắt buộc phân lớp `router → service → repository`, tiêm `Clock` (`Asia/Ho_Chi_Minh`) và khóa dòng `SELECT ... FOR UPDATE` cho mọi giao dịch sức chứa/duyệt.
  - **Frontend (TypeScript + React 18):** `ESLint` (`--max-warnings 0`), `Prettier`, `tsc --noEmit` (`strict: true`, hạn chế `any`), gom toàn bộ HTTP call qua `src/api/client.ts`.
  - **Quy ước Commit & Nhánh:** `Conventional Commits` (`feat:`, `fix:`, `test:`, `docs:`, `chore:`), nhánh `feat|fix|test|docs|chore/CH-<số>-<mô-tả>`. Mọi PR đều đi qua script kiểm tra tự động `scripts/check_pr.py` (yêu cầu liên kết issue, mã FR/UC, bảng bằng chứng và cập nhật `AI-LOG.md`).
- **Thống kê Pull Requests (tính đến `bd07202`, 20/12/2026):**
  - Tổng số PR đã merge vào `main`: **61 PR** (gồm **41 PR** do thành viên nhóm thực hiện: Phạm Nhựt Anh 24, Nguyễn Trường Sơn 14, Ngô Trung Nghĩa 3; và 20 PR cập nhật dependency từ Dependabot).
  - Trong 41 PR của thành viên, **15 PR** có nhận xét review trực tiếp/trao đổi kỹ thuật trên GitHub (cùng 6 PR đang mở `#173`, `#176`, `#178`, `#183`, `#184`, `#186` đều đang có peer review chi tiết giữa Sơn, Nhựt Anh và Trung Nghĩa).
- **Ví dụ thực tế về Peer Review giúp phát hiện lỗi / tối ưu code (trích dẫn cho báo cáo):**
  1. **PR `#158` (`CH-401` NotificationService — Review giữa Sơn & Trung Nghĩa):** Rà soát phát hiện `build_release_task()` trong lifespan chưa nhận `application.dependency_overrides` (gây rò `_engine()`/`SystemClock()` ở test HTTP) và đề xuất tối ưu `insert_message_if_absent` bằng `INSERT ... ON CONFLICT DO NOTHING RETURNING` giảm 1 lượt `SELECT` dư thừa; đã sửa ở commit `5ee2126` trước khi merge.
  2. **PR `#130` (`F04` thông báo N1/N2 — Sơn nhận xét cho Nhựt Anh):** Phát hiện nội dung thông báo N1/N2 chưa đồng bộ tiếng Anh theo `AGENTS.md §5` và thiếu giờ bắt đầu theo múi giờ `Asia/Ho_Chi_Minh` (PA2 trang 39); đã mở issue `#136` và sửa dứt điểm kèm test qua mốc nửa đêm UTC/ICT.
  3. **PR `#173` & PR `#186` (`TC-96` mở rộng — Trung Nghĩa review cho Nhựt Anh):** Phát hiện fixture `scheduler_credentials` thiếu clear/dispose cache `@lru_cache` của `app.core.database._engine`, đồng thời phát hiện 4 lỗ hổng ca âm tập người nhận (vd: follower `Disabled` thiếu `mssv` làm lẫn điều kiện lọc, `revision` chưa seed follower để kiểm không phát `N7`, và `event_cancel` thiếu `ParticipationChange` sẽ lỗi `TypeError` khi nối `/cancel`).

---

### 2.4 Static Analysis (Phân tích tĩnh mã nguồn)

- **Công cụ sử dụng:**
  - Backend: `Ruff` (`ruff check .`, `ruff format --check .`), `mypy` (`mypy app`, strict mode), và GitHub `CodeQL` (Python & GitHub Actions).
  - Frontend: `ESLint` (`eslint . --max-warnings 0`), `Prettier` (`prettier --check src tests`), `TypeScript` (`tsc --noEmit`), và GitHub `CodeQL` (JavaScript/TypeScript).
- **Các lỗi/cảnh báo chính đã phát hiện và xử lý sạch:**
  - `#106` (`fix(events)`): sửa lỗi `Ruff` `UP042` (dùng `StrEnum` thay `class(str, Enum)`) và `E501` (dòng vượt 100 ký tự) trên `main`.
  - `#171` / PR `#172` (`fix(frontend)`): xử lý xung đột Dependabot nâng `typescript` lên `7.0.2` làm vỡ `typescript-eslint`, ghim lại tương thích TypeScript 5.9 để `eslint` & `tsc` xanh trở lại.
  - Rà soát `mypy strict`: bổ sung type annotations đầy đủ, ép kiểu an toàn cho `dependency_overrides` và kiểm `isinstance(notice.kind, NoticeKind)` ở `app/notifications/service.py`.
- **Kết quả chạy thực tế trên `main` (`bd07202`, ngày 20/12/2026) — `0 errors / passed`:**
  - **Backend (`back-end/`):**
    - `ruff check .` → `All checks passed!`
    - `ruff format --check .` → `105 files already formatted`
    - `mypy app` → `Success: no issues found in 47 source files`
  - **Frontend (`front-end/`):**
    - `npm run lint` (`eslint . --max-warnings 0`) → `0 errors, 0 warnings`
    - `npm run format:check` → `All matched files use Prettier code style!`
    - `npm run typecheck` (`tsc --noEmit`) → `0 errors`
    - `npm test` (`vitest run`) → `5 passed (5 files), 22 passed (22 tests)`
    - `npm run build` (`vite build`) → `✓ built in 289ms`
  - **Scripts kiểm soát quy trình (gốc repo):**
    - `python -m unittest discover -s scripts/tests` → `Ran 24 tests — OK`
  - **CI GitHub Actions trên `main` (`bd07202`):** `backend`, `frontend`, `checks`, `CodeQL` đều **PASSED** ([Run #50499213934](https://github.com/ltnghia2422-bit/CampusHub/actions/runs/50499213934)). *(Chụp ảnh màn hình terminal & dấu tích xanh CI run này để dán trực tiếp vào báo cáo PA5.)*

---

### 2.5 Deviations from the Design (Sai lệch so với thiết kế PA3)

| # | Mục PA3 gốc | Thực tế cài đặt | Lý do kỹ thuật |
|---|---|---|---|
| 1 | Cấu trúc thư mục `/src` trong PA1/PA3 | Tách thành `back-end/` và `front-end/` ở gốc repo | Tách rõ toolchain Python (FastAPI/Alembic/Ruff/mypy) và Node.js (React/Vite/ESLint/Vitest), tránh trộn cấu hình lint/build |
| 2 | PA3 chưa đặc tả chi tiết danh sách REST endpoints & JSON case | Chuẩn hóa REST `/api/*`, toàn bộ JSON dùng `camelCase`, `extra="forbid"`, giờ `Asia/Ho_Chi_Minh` | Đồng bộ giữa 5 thành viên backend/frontend, ngăn sai chính tả trường request gây lỗi ngầm |
| 3 | PA3 CMP-03 gom quản lý sự kiện và duyệt sự kiện trong `events/` | Tách riêng `app/events/{reviews,review_router,review_schemas}.py` và mount `/api/admin/reviews` | Giữ đúng ranh giới CMP-03 nhưng cho phép phát triển F07 song song với nhánh F02/F03 (`back-end-events`) mà không gây xung đột merge |
| 4 | Issue `#108` từng đề cập thêm `record_tag_notification` | Giữ nguyên schema `notification_messages` chuẩn PA2 §5.3 / PA3 §5.2.16 (`N1–N9`, `PendingFullFailure`, `(kind = 'N9') = (event_id IS NULL)`) | Không phá vỡ baseline PA2/PA3 khi chưa có Change Request cho thông báo Tag |
| 5 | PA3 chưa nêu rõ chống gửi trùng khi retry mạng cho `N8`/`N9` | Bổ sung header tùy chọn `Idempotency-Key` trên `POST /api/notifications/events/{eventId}/send` và `/broadcast` | Bảo đảm người dùng/mạng thử lại không làm nhân đôi thông báo tới hàng trăm tài khoản, vẫn giữ tương thích khi không gửi header |
| 6 | PA3 ERD có 16 bảng cốt lõi MVP | Bổ sung migration `0004_attendance` (`participations.attended_at`, `attended_by`) cho mở rộng F08-B *(và các mở rộng Could-have qua CR cô lập như F09-A, F01-EXT, F06-EXT nếu được duyệt)* | Phục vụ nâng cao sau MVP theo cơ chế additive migration (`alembic downgrade` sạch), không làm thay đổi hành vi lõi F01–F07 |
| 7 | Slide 09 ưu tiên ngôn ngữ tĩnh cho backend | Giữ FastAPI/Python theo PA1/PA3 ADR-001, bù bằng `mypy --strict` + `Pydantic` + `Ruff` bắt buộc trong CI | Tuân thủ quyết định kiến trúc đã đóng băng ở PA3 đồng thời vẫn bảo đảm an toàn kiểu tĩnh |

---

## Phụ lục bàn giao cho các mục khác của PA5

### A. Số liệu Coverage tầng Business Logic gửi Tester (PA5 Mục 3 — Phạm Nhựt Anh)

Số liệu `pytest --cov --cov-branch` đo trực tiếp trên PostgreSQL 15 (GitHub Actions CI):

| Module / Tệp Business Logic | Stmts | Miss | Branch | BrPart | Độ bao phủ |
|---|---:|---:|---:|---:|---:|
| `app/auth/service.py` (`IdentityService` / `AuthService`) | 245 | 5 | 50 | 3 | **97%** |
| `app/registrations/service.py` (`RegistrationService`) | 188 | 0 | 66 | 0 | **100%** |
| `app/events/reviews.py` (`EventReviewService` — F07) | 172 | 6 | 50 | 6 | **95%** *(router & schemas 100%, tổng F07 **97%**)* |
| `app/notifications/` (tổng hợp CMP-05 trên `main` `#159`) | — | — | — | — | **98%** *(`router` 100% · `schemas` 100% · `service` 99% · `repository` 95%)* |
| `app/events/{service,tags}.py` *(chờ ghép nhánh `back-end-events`)* | 392 | 266 | 124 | 0 | **25%** *(sẽ tăng khi Lead merge F02/F03)* |

Lệnh để chụp ảnh HTML/Terminal coverage mới nhất trên PostgreSQL 15:
```powershell
cd back-end
$env:TEST_DATABASE_URL = "postgresql+psycopg://<user>:<pass>@localhost:5432/campushub_test"
pytest -W error --cov=app.notifications --cov=app.events.reviews --cov=app.events.review_router --cov=app.events.review_schemas --cov-branch --cov-report=term-missing --cov-report=html
```

### B. Bằng chứng đóng góp gửi Lead (PA5 Mục 1 — Lưu Trọng Nghĩa)
- **Thành viên:** Ngô Trung Nghĩa (`@ntnghia1612`) — Vai trò: Backend Developer (F06 Notifications & F07 Admin Reviews)
- **PR đã merge vào `main`:**
  - PR `#158` (`5ee2126`) — `CH-401` (`#22`, `Refs #108`): `NotificationService.record_outcome` + tích hợp `Registrations` & `PriorityReleaseTask`.
  - PR `#159` (`3e44c0b` / merge `49251fd`) — `CH-402..405` (`#23–#25`, `Refs #26`): 7 endpoint F06 + `Idempotency-Key` + Follow/Unfollow.
  - PR `#170` (`6f9c415` / merge `689048c`) — `CH-301..303` (`#40–#42`, `Closes #26, #108`): F07 Admin Event Reviews nguyên tử (`events -> event_reviews`) + ma trận phân quyền 6 vai trò.
- **Peer Review & Phối hợp chất lượng:** Review chi tiết PR `#173`, `#176`, `#184`, `#186`, xác nhận `#108`, góp ý CR `#180`.

### C. Phần "Thành viên kiểm tra và chỉnh sửa" cần điền cho `AI-024`, `AI-025`, `AI-026` (PA5 Mục 7 & `docs/ai-usage/AI-LOG.md`)
- **`AI-024` (`#158`):** Đã tự kiểm tra giao dịch `record_outcome` không tự commit, yêu cầu bổ sung truyền `dependency_overrides` vào `build_release_task()`, tối ưu `INSERT ... ON CONFLICT DO NOTHING RETURNING`, chạy lại `ruff`/`mypy`/`pytest -W error` và xác minh CI xanh trước khi nhờ Sơn review & Lead merge.
- **`AI-025` (`#159`):** Đã rà soát quyền sở hữu `N8` (khóa sự kiện sau kiểm tra Organizer), rà soát riêng tư `404` khi đánh dấu đọc tin người khác, bổ sung `Idempotency-Key` chống gửi trùng cho `N8`/`N9` và kiểm lại toàn bộ 7 API với coverage 98%.
- **`AI-026` (`#170`):** Đã rà soát thứ tự khóa `events -> event_reviews` và gọi lại `require_admin` sau khóa, sửa hàng đợi `GET /api/admin/reviews` mặc định chỉ lọc attempt đang mở khớp partial index `ix_event_reviews_queue`, bổ sung test race 2 Admin (`Barrier(2)`) và ma trận phân quyền 6 vai trò.

---

### D. Phần việc và bằng chứng của Nguyễn Trường Sơn (24127233) cho PA5 Mục 2

> Bản nháp ghi trạng thái ngày 20/12/2026. Số liệu kiểm chứng chạy trên nội dung `main` `2644085` (sau PR #212; kiểm lại trên nhánh `docs/PA5-son-final-evidence` đã gộp `main`), PostgreSQL 15, trừ khi ghi khác. Chưa phải báo cáo PA5 hoàn chỉnh. Phần xác nhận của thành viên (human verification) nằm ở `docs/ai-usage/AI-LOG.md` và do Sơn tự điền.

**D.1 Đã merge vào `main`**

| Nhóm | PR | Nội dung |
|---|---|---|
| Nền tảng | #80, #81, #82, #104, #105 | Phase 0, core (cấu hình, giao dịch, Clock, lỗi chuẩn), models và migration, băm mật khẩu và JWT |
| F01 | #141, #145–#151 | IdentityService và dependency phân quyền, đăng ký, đăng nhập, đăng xuất và thu hồi token, seed, Admin đổi MSSV/vai trò/trạng thái, yêu cầu Organizer, danh sách tài khoản |
| CH-604 | #156, #207 | workflow release tick (chỉ `workflow_dispatch`, cron tắt), bằng chứng nghiệm thu |
| CH-802 | #206 | ma trận RBAC và riêng tư: 44 endpoint × Visitor và 9 chủ thể, kiểm không đổi dữ liệu khi bị từ chối |
| F09-A (nâng cao) | #183, #208 | To-Do theo học kỳ và nút Save to To-Do ở SCR-04 |
| F01-EXT (nâng cao) | #209 | khóa đăng nhập 15 phút sau 5 lần sai |
| Tài liệu PA5 | #178, #199, #210 | đồng bộ trạng thái, phụ lục D |

**D.2 Đang mở**

| Việc | PR/Issue | Trạng thái |
|---|---|---|
| CH-807 (OWASP, CORS) | PR #212 đã merge (`2644085`), issue #65 đã đóng | xong; bằng chứng ở `docs/management/ch-807-security-review.md` |
| CR #180 (F09-A, F01-EXT) | issue #180 | Lead đã phê duyệt ngày 20/12 (comment 09:07 UTC); issue vẫn mở, đã nhờ Lead đóng hoặc nêu biểu quyết còn thiếu (chưa có phản hồi) |
| #214, #215 (phát hiện CH-807) | issue `needs-triage` | chưa có triage của Lead |
| PR #213 (bằng chứng cuối) | PR | đã merge bởi Lead (không có review nào) |
| #216 / PR #217 (fixture RBAC #206) | issue + PR | **đã xong**: PR #217 merged, #216 đóng 20/12; Nhựt Anh tự chạy lại và xác nhận |
| CR #191 (F06-EXT email) | issue | Lead phê duyệt và đóng 20/12 (09:07 UTC); PR #193 đã merge |
| #218 (README: thiếu proxy Vite `/api`) | issue `needs-triage` | chờ Lead/Quân |

Đóng: #17 (TC-80), #53 (CH-604), #60 (CH-802), #181, #182, #67. CH-805 (#63, phần backend) đã đóng; log static analysis ở `docs/management/evidence/ch-805-backend-static-analysis.txt`.

**D.3 Kết quả kiểm chứng trên nội dung `main` `2644085` (PostgreSQL 15)**

| Hạng mục | Kết quả |
|---|---|
| `ruff check .`, `ruff format --check .` (140 file), `mypy app` (58 file) | sạch |
| `pytest -W error` | 994 passed, 2 skipped |
| Coverage backend (`--cov=app`, có nhánh) | 94% (4349 câu lệnh, 208 chưa phủ) |
| Frontend `lint`, `format:check`, `typecheck`, `build` | sạch |
| Vitest | 74/74 (12 file) |
| `npm audit` | 0 vulnerabilities |
| `python -m unittest discover -s scripts/tests` | 24/24 |
| Alembic (DB riêng, tạo rồi xóa) | một head `0008_login_lockout`; upgrade, downgrade base, upgrade, `check` sạch |
| CodeQL | 0 alert mở (kiểm qua API, 20/12) |

Kết quả 971 passed (coverage 94%, 4328 câu lệnh) trên `main` `f94aeb9` trước PR #212 đã được thay bằng số liệu trên. PR #212 (CORS) đã vào `main` ở `2644085`.

**D.4 Bằng chứng E2E trình duyệt (Chromium qua Playwright MCP, 20/12/2026)**

Môi trường: backend uvicorn trên DB PostgreSQL 15 riêng (`campushub_e2e`, đã xóa sau khi chạy), Vite với proxy `/api` tạm (file cấu hình tạm, không commit), `CORS_ALLOW_ORIGINS=http://localhost:5173`. Chạy trên cây làm việc gồm `main` `33b3163` (có lockout, F09-A) cộng nhánh CH-807; lần bổ sung 20/12 chạy trên nhánh `docs/PA5-son-final-evidence` đã gộp `main` `2644085`. Ảnh ở `docs/management/evidence/`.

- **F01-EXT trên SCR-01:** 5 lần sai liên tiếp đều hiện "Email or password is incorrect."; lần 6 với **mật khẩu đúng** hiện "Too many failed attempts. Try again in 15 minutes." và không có token (`e2e-f01ext-lockout-scr01.png`). DB ghi `failed_login_attempts = 5`. Hết khóa được mô phỏng bằng cách đặt `locked_until` về quá khứ trong DB (không chờ 15 phút thật): đăng nhập đúng thành công. Mốc 14:59 và 15:01 chỉ được kiểm bằng test tích hợp có `FixedClock`.
- **F09-A:** Student có MSSV đăng nhập, mở SCR-04 sự kiện Published, bấm Save to To-Do rồi Add to list, hiện "Saved to your To-Do list." (`e2e-f09a-save-from-scr04.png`); mục xuất hiện ở Study Corner kèm `event #1` và `relatedEventId = 1` (`e2e-f09a-study-corner.png`). Đã kiểm tạo mục mới, đánh dấu hoàn thành (còn sau reload), sửa tiêu đề và mô tả (còn sau reload), xóa, lọc theo học kỳ. Lần gọi xóa trong kịch bản chọn nhầm nút Delete đầu tiên nên cả hai mục bị xóa; kết quả xóa vẫn đúng. Lọc theo học kỳ được kiểm riêng ở lần chạy bổ sung (DB tạm `campushub_e2e`, 4 mục ở năm 2026-2027 học kỳ 1/2/Hè và năm 2025-2026): chọn Semester 1 chỉ hiện mục học kỳ 1, Semester 2 chỉ mục học kỳ 2, Summer chỉ mục Hè, đổi năm học sang 2025-2026 chỉ hiện mục năm đó, quay lại 2026-2027 học kỳ 1 hiện lại đúng mục (`e2e-f09a-filter-semester-2.png`). Trạng thái bộ lọc không được giữ sau reload (chưa kiểm cụ thể; không có yêu cầu).
- **Cách ly và quyền:** Student thứ hai thấy danh sách rỗng, `PATCH` và `DELETE` mục của người khác trả 404; tài khoản không có MSSV thấy "Only students with an assigned MSSV can use the To-Do list." (`e2e-f09a-user-without-mssv.png`); Visitor không thấy nút Save và `/student/todos` chuyển về `/login?returnTo=...`; sự kiện Draft hiện "This event does not exist or is not available." và không có nút Save.
- **Giới hạn:** một trình duyệt (Chromium), một cỡ màn hình; hết khóa 15 phút của lockout chỉ mô phỏng bằng DB; kịch bản xóa lần đầu chọn nhầm nút nên xóa cả hai mục (kết quả xóa vẫn đúng); không có E2E tự động hóa trong repo cho hai tính năng này (khác với `#211` của Nhựt Anh cho SCR-04 và đăng ký).

**D.5 Sai lệch so với PA (Deviations) cần đưa vào PA5**

1. **TC-80 P3d:** PA4 kỳ vọng 409 khi hai Admin thu hồi quyền chéo; hệ thống trả **403** vì sau khóa người thua không còn quyền Admin (ADR-003, Assumption A9). Lead giữ 403 tại #17.
2. **Nghiệm thu local thay vì cloud:** Lead chốt tại #67 chỉ nghiệm thu PostgreSQL + FastAPI + Vite cục bộ và CI GitHub Actions. **NFR-06 (HTTPS) và TC-93, TLS của cơ sở dữ liệu chưa được kiểm chứng**, không đánh dấu Pass. Cron Scheduler tắt cho tới khi có `API_BASE_URL` và `SCHEDULER_SECRET` trên GitHub và một lần `workflow_dispatch` thật.
3. **Bảng và migration ngoài PA3 (16 bảng):** `student_todos` (F09-A, `0006_student_todos`), cột `users.email_notifications_enabled` (F06-EXT, `0005`), bảng feedback/Q&A của người khác (`0007`), cột `users.failed_login_attempts`, `users.locked_until` (F01-EXT, `0008_login_lockout`). Tất cả additive, `downgrade` sạch.
4. **F01-EXT:** PA3 G-07 và PA4 B03 loại lockout; được CR #180 cho phép. Truy vết chính **FR-04 / BR-18 / AC-F01-3**; FR-63/FR-63.1 chỉ là tham chiếu sang tài liệu nâng cao (PA2 dừng ở FR-62). Hợp đồng lỗi: HTTP **429**, mã `account_locked`, header `Retry-After`, trường `retryAfterSeconds`; lần sai thứ 5 vẫn trả 401 `invalid_credentials`. Tài khoản Disabled không bị đếm. Cột lockout khai báo `deferred` và truy cập bằng Core để F01 vẫn chạy khi chưa áp migration 0008.
5. **F09-A:** FR-57 thuộc PA2 (Could, ngoài MVP); FR-57.1 chỉ có ở tài liệu nâng cao. Không có TC PA4. Endpoint nhận cả `academicYear` và `academic_year`.
6. **Hợp đồng JSON của Events:** API sự kiện dùng `snake_case`, các module khác dùng `camelCase`; frontend xử lý theo từng module.

**D.6 Rủi ro và phát hiện bảo mật cần ghi**

- **Account DoS:** kẻ biết email có thể khóa nạn nhân 15 phút liên tục (đúng PA2, không có giới hạn theo IP).
- **Account Enumeration:** phản hồi 429 `account_locked` chỉ xảy ra với email có thật.
- Không có Admin mở khóa sớm (PA2 không yêu cầu).
- Lead đã merge PR #209 nhưng **chưa trả lời bằng văn bản** bốn câu hỏi chính sách ở #181 (429, enumeration, không mở khóa sớm, DoS); các điểm trên đang theo đề xuất của Sơn.
- Phát hiện từ CH-807, đã mở issue `needs-triage` chờ Lead: #214 (`fullName` không giới hạn độ dài), #215 (`/docs` và `/openapi.json` luôn bật). Chi tiết ở `docs/management/ch-807-security-review.md`.
- Hành vi theo thiết kế (CH-802): đăng ký sự kiện mở cho mọi tài khoản Active (không MSSV vào PendingConfirmation); former Organizer vẫn đọc được sự kiện mình sở hữu; `/api/events` và `/api/tags` công khai bỏ qua `Authorization`.

**D.7 Peer review đã đăng (comment, không phải approval chính thức)**

PR #173, #176, #184, #186, #187, #189, #190, #193. Kết quả đáng ghi: kiểm đột biến cho thấy test khóa/FIFO của #173, rollback của #176 và 7 trong 8 đột biến trên repository của #189 được test bắt; thứ tự lịch sử My Registrations sống sót cả bộ test (khoảng trống oracle); review #186 của Sơn đã nói quá về ca âm N7 (Trung Nghĩa chỉ ra, đã đính chính); #193 lúc đầu có 3 ca tích hợp chưa chạy được vì gọi sai helper, sau đó đã sửa; đo trực tiếp cho thấy đường scheduler gửi email đồng bộ (đã ghi trong STATUS của #193).

**D.8 Môi trường kiểm thử và hướng dẫn tái lập**

- PostgreSQL 15 (docker compose, cổng 5433 trên máy Sơn). `TEST_DATABASE_URL` phải trỏ DB tên kết thúc `_test` (test xóa mọi bảng). `JWT_SECRET` ≥ 32 ký tự.
- Backend: `cd back-end && alembic upgrade head`; seed: `python -m app.seed` (10 tag, Admin đầu tiên nếu đặt `SEED_ADMIN_EMAIL` và `SEED_ADMIN_PASSWORD`, MSSV mẫu tùy chọn). Kiểm migration: `alembic heads` (một head), upgrade, downgrade base, upgrade, `alembic check`.
- `CORS_ALLOW_ORIGINS` (sau PR #212): danh sách origin chính xác, mặc định `http://localhost:5173`, không wildcard.
- Chạy cục bộ: `uvicorn app.main:app --port 8000`; frontend gọi `/api/...` tương đối. Đã kiểm trên worktree sạch (20/12): làm đúng README thì `GET localhost:5173/api/tags` trả `text/html` (index.html), chỉ `localhost:8000/api/tags` trả JSON, nên frontend không tới được backend nếu không có proxy `/api` của Vite (chưa có trong `vite.config.ts`). Issue #218 chờ Lead/Quân; lệnh chạy được hiện nay cần cấu hình Vite tạm với `server.proxy`.

**D.9 Truy vết**

Mã mở rộng ở `docs/traceability-extensions.md` (đã cập nhật trong cùng PR). `docs/traceability.md` do `scripts/trace.py` sinh, không sửa tay.

**D.10 Giới hạn của bằng chứng**

Chưa kiểm nhiều trình duyệt hay trình đọc màn hình; chưa kiểm trên triển khai thật; không có TC PA4 cho F09-A và F01-EXT; chưa có người khác review F09-A và F01-EXT (đã merge theo quyết định của Lead). Số liệu coverage 94% là toàn `app/` trên `main` `f94aeb9`, không riêng từng module.

**D.11 Báo cáo bổ sung của Sơn (20/12, sau #213)**

- `docs/management/pa4-unit-integration-report-son.md`: metadata môi trường, coverage thực (94%), bảng PA4 TC → test → kết quả → trạng thái; Pass chính thức chưa gán (đa số **Partial**; TC-93 **Blocked**; 65 mã TC chưa có test gắn mã; PA4-DEMO-v1 chưa tồn tại).
- `docs/management/repo-governance-report-son.md` (PA1 WBS 1.6.2): `main` chưa được bảo vệ; trong 68 PR đã merge (không tính Dependabot) chỉ 3 có approval chính thức; 14/191 commit không theo Conventional Commits; không thấy secret trong Git theo quét mẫu.
