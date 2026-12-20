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

### 2.2 Feature Status (Trạng thái tính năng F01–F11 & UC-01–UC-23)

> **Lưu ý khi chốt bản cuối:** Cập nhật cột trạng thái của F02/F03 và phần FE ngay sau khi nhánh `back-end-events` và các PR frontend của Quân/Lưu merge vào `main` trước tag `v1.0.0`.

| Nhóm | Ưu tiên (PA2) | Use Cases | Trạng thái trên `main` (`bd07202`) | Ghi chú / Truy vết PR |
|---|---|---|---|---|
| **F01 — Authentication & Identity** | Must | UC-01, UC-02, UC-03, UC-20 | **Done (BE)** · FE đang mở PR `#190` | BE hoàn thiện 100% (`#145–#151`, `#148` seed); FE SCR-01/02 đang review ở `#190` |
| **F02 — Event Discovery** | Must | UC-04, UC-05 | **Partial** *(chờ ghép `back-end-events` + FE)* | Schema & contract sẵn sàng; chờ Lead chốt `#110` và merge nhánh `back-end-events` |
| **F03 — Event Management & Tags** | Must | UC-06, UC-07, UC-08, UC-09, UC-21, UC-22 | **Partial** *(chờ ghép `back-end-events` + FE)* | Tích hợp hủy sự kiện `N4` (`#109`) đang phối hợp ghép nhánh `back-end-events` |
| **F04 — Event Registration & Release** | Must | UC-10, UC-11 | **Done (BE + Scheduler)** | Nối `Auth` (`#144`), `NotificationService` thật (`#158`), `PriorityReleaseTask` startup + webhook (`#154`, `#156`) |
| **F05 — Participant Management** | Must | UC-12, UC-13 | **Done (BE)** | Roster tìm/lọc + lịch sử cá nhân đã merge và nối Auth |
| **F06 — Notifications & Follow** | Must | UC-14, UC-15, UC-16, UC-17, UC-23 | **Done (BE)** | Đủ `record_outcome` (`#158`), 7 API hộp thư/N8/N9/Follow + `Idempotency-Key` (`#159`), `N7` (`#170`) |
| **F07 — Admin Review & Moderation** | Must | UC-18, UC-19 | **Done (BE)** | Quản lý tài khoản/MSSV/yêu cầu Organizer (`#149–#151`) + hàng đợi & quyết định duyệt nguyên tử (`#170`) |
| **F08 — Statistics & Attendance** | Could | *(ngoài UC-01..23)* | **Done (Mở rộng sau MVP)** | Đã merge F08-A thống kê (`#128`) & F08-B điểm danh (`#129`, migration `0004_attendance`) + đồng bộ FE client (`#155`) |
| **F09 — Personal To-Do & DRL** | Could | *(ngoài UC-01..23)* | **Deferred under D07** *(F09-A đang chờ CR `#180` / PR `#183`)* | `F09-B` (DRL cổng trường) hoãn theo D07; `F09-A` có PR cô lập chờ duyệt CR |
| **F10 — Volunteer Recruitment** | Could | *(ngoài UC-01..23)* | **Not done — Deferred under D07** | Loại khỏi phạm vi MVP theo quyết định D07 |
| **F11 — Multi-Platform Sharing** | Could | *(ngoài UC-01..23)* | **Not done — Deferred under D07** | Loại khỏi phạm vi MVP theo quyết định D07 |
| **F06-EXT (FR-44 / N11) — Email Copy** | Could | *(mở rộng F06)* | **Deferred under D07** *(triển khai nhánh CR cô lập)* | Tùy chọn bật/tắt + gửi email bất đồng bộ sau commit qua `BackgroundTasks` (chờ duyệt CR `#191` / PR `#193`) |

#### Chi tiết 23 Use Cases (`UC-01`–`UC-23`, theo tiêu đề PA2 §7)

| Mã UC | Tên Use Case (PA2 §7) | Tính năng | Trạng thái trên `main` (`bd07202`) | Ghi chú / PR |
|---|---|---|---|---|
| **UC-01** | Register User Account | F01 | **Done (BE)** · FE PR `#190` | `POST /api/auth/register` (`#145`) |
| **UC-02** | Log In | F01 | **Done (BE)** · FE PR `#190` | `POST /api/auth/login`, `GET /api/auth/me` (`#146`) |
| **UC-03** | Manage MSSV and Organizer Permissions | F01 | **Done (BE)** | `PATCH /api/auth/accounts/{id}`, `/organizer-requests` (`#149`, `#150`) |
| **UC-04** | Browse, Search and Filter Events | F02 | **Partial** | Chờ ghép nhánh `back-end-events` & FE (`#110`) |
| **UC-05** | View Event Details | F02 | **Partial** | Chờ ghép nhánh `back-end-events` & FE (`#110`) |
| **UC-06** | Create Event | F03 | **Partial** | Chờ ghép nhánh `back-end-events` & FE |
| **UC-07** | Edit Event | F03 | **Partial** | Chờ ghép nhánh `back-end-events` & FE |
| **UC-08** | Submit Event for Approval | F03 | **Partial** | Chờ ghép nhánh `back-end-events` & FE |
| **UC-09** | Cancel Event | F03 | **Partial** | Phía Registrations `cancel_for_event` sẵn sàng; chờ ghép `back-end-events` (`#109`) |
| **UC-10** | Register for Event | F04 | **Done (BE + Scheduler)** | `POST /api/registrations/events/{eventId}` + `PriorityReleaseTask` (`#144`, `#154`, `#156`, `#158`) |
| **UC-11** | Cancel Registration | F04 | **Done (BE)** | Hủy `Registered` / rút `Pending` theo `cycle_no` (`#144`, `#158`) |
| **UC-12** | View Registrant List | F05 | **Done (BE)** | Roster tìm/lọc + thống kê riêng (`#144`) |
| **UC-13** | View My Registrations | F05 | **Done (BE)** | Lịch sử cá nhân có phân trang (`#144`) |
| **UC-14** | View Notifications | F06 | **Done (BE)** | Hộp thư, `unreadCount`, đánh dấu đọc một/tất cả (`#159`) |
| **UC-15** | Send Notification to Participants | F06 | **Done (BE)** | `N8` + `Idempotency-Key` (`#159`) |
| **UC-16** | Publish Admin Notice | F06 | **Done (BE)** | `N9` + `Idempotency-Key` (`#159`) |
| **UC-17** | Generate Automatic Notification | F06 | **Done (BE)** | `NotificationService.record_outcome` cùng `Tx` (`#158`) |
| **UC-18** | Review and Decide on Event | F07 | **Done (BE)** | `/api/admin/reviews` hàng đợi & quyết định nguyên tử (`#170`) |
| **UC-19** | View Registered Accounts | F07 | **Done (BE)** | Danh sách tài khoản, `eligible-students`, `organizer-requests` (`#151`) |
| **UC-20** | Log Out | F01 | **Done (BE)** · FE PR `#190` | Thu hồi JWT server-side (`#147`) |
| **UC-21** | Delete Draft Event | F03 | **Partial** | Chờ ghép nhánh `back-end-events` & FE |
| **UC-22** | View My Events | F03 | **Partial** | Chờ ghép nhánh `back-end-events` & FE |
| **UC-23** | Follow or Unfollow Organizer | F06 | **Done (BE)** | Follow/unfollow + phát `N7` lần đăng đầu (`#159`, `#170`) |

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

> Bản nháp, ghi trạng thái ngày 20/12/2026 trên `main` `e07641a`. Chỉ ghi việc đã kiểm chứng; chưa phải báo cáo PA5 hoàn chỉnh. Phần xác nhận của thành viên (human verification) nằm ở `docs/ai-usage/AI-LOG.md` và do Sơn tự điền.

**D.1 Đã merge vào `main` (phần Sơn)**

| Nhóm | PR | Ghi chú |
|---|---|---|
| Nền tảng (Phase 0, core, models, migration) | `#80`, `#81`, `#82`, `#104`, `#105` | cấu hình, giao dịch dùng chung, `Clock`, lỗi chuẩn, bảng danh tính/sự kiện/tham gia/thông báo, băm mật khẩu và JWT |
| F01 backend | `#141`, `#145`, `#146`, `#147`, `#148`, `#149`, `#150`, `#151` | `IdentityService`, đăng ký, đăng nhập và `me`, đăng xuất và thu hồi token, seed, Admin đổi MSSV/vai trò/trạng thái, yêu cầu Organizer, danh sách |
| CI và vận hành | `#156` | `release-tick.yml` chỉ chạy tay, `dry_run` mặc định `true`, lịch (cron) đang tắt |
| Tài liệu | `#178` | đồng bộ STATUS/AI-LOG 20/12 |

**D.2 Nhiệm vụ bắt buộc còn lại (trạng thái GitHub 20/12, chưa có phản hồi mới của Lead)**

| Issue | Trạng thái | Chặn bởi |
|---|---|---|
| CH-802 `#60` (ma trận phân quyền và riêng tư) | PR `#206` chờ review | 44 endpoint × Visitor + 9 chủ thể trên PostgreSQL 15; `pytest -W error` 962 passed; 3/3 mutation bị bắt; không phát hiện lỗ hổng |
| CH-807 `#65` (rà soát OWASP) | mở, chưa bắt đầu | phụ thuộc `#60` chưa đóng (PR `#206`); CORS theo `#67` (`CORS_ALLOW_ORIGINS`, không wildcard) làm sau |
| CH-604 `#53` / `#157` | PR `#207` (bằng chứng) | `scripts/tests` 24/24; idempotency release trên PostgreSQL: tick 1 `processed 2`, tick 2 `processed 0`; cron vẫn tắt, chờ `API_BASE_URL`, `SCHEDULER_SECRET` và một lần `workflow_dispatch` thật |
| TC-80 `#17` | đóng | Lead giữ **403** cho P3d (hai Admin thu hồi chéo): sau khóa người thua không còn quyền Admin (PA3 ADR-003, PA4 A9); **Deviation:** TC-80 P3d kỳ vọng 409 |
| CH-901 `#67` (triển khai Neon, Render, Vercel) | đóng (`not_planned`) | |

**D.3 Tính năng nâng cao tự đăng ký (ngoài MVP, chờ Change Request)**

| Tính năng | Trạng thái chính xác | Bằng chứng |
|---|---|---|
| F09-A To-Do (`FR-57`, `FR-57.1`; issue `#182`, CR `#180`) | **Đã merge `#183`** (backend, `/student/todos`, migration `0006_student_todos`). PR `#208` gắn `SaveToTodoButton` vào SCR-04 (Vitest 73/73); **chưa có E2E trình duyệt cho SCR-04** | `#208` chờ review; không có TC PA4 |
| F01-EXT Lockout (`BR-18`, `AC-F01-3`; issue `#181`) | **Đã cài đặt ở PR `#209`, chờ review.** Migration `0008_login_lockout`; 429 `account_locked`; 9 test lockout, `pytest -W error` 883 passed trên nhánh; mutation bỏ `FOR UPDATE` bị bắt | rủi ro DoS tài khoản cần ghi vào PA5; 4 quyết định chính sách dùng đề xuất, chờ Lead xác nhận |

**D.4 Peer review đã đăng (comment, không phải approval chính thức)**
`#173`, `#176`, `#184`, `#186`, `#187`, `#189`, `#190`, `#193`. Kết quả đáng ghi: kiểm đột biến cho thấy test khóa/FIFO của `#173`, rollback của `#176` và 7 trong 8 đột biến trên repository của `#189` được test bắt; thứ tự lịch sử My Registrations sống sót cả bộ test (khoảng trống oracle); review `#186` của tôi đã nói quá về ca âm N7 (Trung Nghĩa chỉ ra, đã đính chính); `#193` lúc đầu có 3 ca tích hợp chưa chạy được vì gọi sai helper, sau đó đã sửa; đo trực tiếp cho thấy đường scheduler gửi email đồng bộ (đã ghi trong STATUS của `#193`).

**D.5 Điểm bản nháp (mục 2.2, 2.3, 2.5) cần Trung Nghĩa cập nhật khi chốt, sau `#190`, `#193`, `#196`, `#197`**
- Mốc `bd07202` đã cũ; `main` hiện ở `e07641a`. F01 phía frontend (SCR-01, SCR-02, Log Out) đã merge ở `#190`; SCR-04 ở `#196` (hiển thị chờ API Events).
- Dòng F06-EXT ghi "chờ `#193`" nhưng `#193` đã merge; `FR-44` vẫn cần CR `#191` được duyệt trước khi tính là Done.
- Mục 2.5 dòng 2 nói "toàn bộ JSON dùng `camelCase`": đúng cho Auth, Registrations, Notifications, F07, nhưng **Events trả `snake_case`** (`EventDetailResponse` không alias, router vẫn 501); đã báo ở `#110`.
- Mục 2.3 liệt kê `#173`, `#176`, `#178`, `#184`, `#186` là PR đang mở: cả năm đã merge (`#186` vào nhánh của `#173`).
- Mục 2.5 dòng 6: migration hiện là `0004_attendance`, `0005_email_notifications`; F09-A dự kiến `0006_student_todos` (nếu CR được duyệt), F01-EXT số kế tiếp.

**D.6 Sai lệch thiết kế cần ghi cho F09-A và F01-EXT (nếu CR được duyệt)**
Bảng thứ 17 `student_todos` và module `todos` chưa có trong PA3; thêm cột `updated_at` so với tài liệu nhóm; PA4 loại FR-57 (Deferred) và loại lockout (B03); tham số lọc `academic_year` (tài liệu nâng cao) khác `academicYear` (quy ước API), endpoint nhận cả hai; `FR-57.1`, `FR-63`, `FR-63.1` không có trong PA2 gốc (PA2 dừng ở `FR-62`), xem `docs/traceability-extensions.md` trên nhánh `#183`.

**D.7 Giới hạn của bằng chứng**
Chưa kiểm nhiều trình duyệt hay trình đọc màn hình; chưa kiểm trên triển khai thật; không có TC PA4 cho F09-A, F01-EXT; chưa có người khác review PR `#183`; các số liệu 787 và 47 là trên nhánh `#183` chứ không phải `main`; bản PA4 chưa có trong repo nên không gán mã TC.
