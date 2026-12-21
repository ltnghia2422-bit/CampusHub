# Weekly Status Report — W09

> **Course:** Introduction to Software Engineering — Software Engineering Department, FIT, HCMUS  
> **Format:** Aligned with `docs/template/WeeklyStatusReport.docx`

## Report Information

| Item | Value |
| --- | --- |
| Team | CampusHub (T07) |
| Week | Week 9 (05/12 – 13/12/2026) |
| Date of meeting | Saturday, 12 December 2026 (7:00 PM – Google Meet) |
| Current phase / PA | PA5 – Implementation, Testing & Deployment (Week 1) |
| Prepared by | Lưu Trọng Nghĩa (24127463 – Team Lead) |
| Overall status | Amber (at risk — high integration volume across FE/BE modules) |

## Task Status

| WBS / Task | Owner | Planned finish | Status | % done | Notes |
| --- | --- | --- | --- | --- | --- |
| 1.5.0 Phase 0 Repo Setup, CI/CD, Alembic Migrations (0001–0003) & Core Models | Nguyễn Trường Sơn | 07/12/2026 | Done | 100% | FastAPI skeleton, PostgreSQL 15 Docker, Ruff/Mypy/Pytest CI, 16 core tables |
| 1.5.1 F01 Auth, RBAC, JWT Revocation & F07 Admin Account/MSSV Management | Nguyễn Trường Sơn | 11/12/2026 | Done | 100% | `/api/auth/*`, `/api/admin/accounts/*`, bcrypt & HS256 JWT (<=60m) |
| 1.5.2 F02–F03 Event Discovery, Lifecycle, Published Revisions & Tag CRUD | Lưu Trọng Nghĩa | 13/12/2026 | In Progress | 85% | Schemas, services, tag approval & `#tag` search done; DB repository & wiring next |
| 1.5.3 F04–F05 Registration, Row-Locking (`FOR UPDATE`), FIFO `S - 72h` Release | Ngô Trung Nghĩa / Nguyễn Trường Sơn | 13/12/2026 | In Progress | 80% | Core transactional registration & priority release task implemented |
| 1.5.4 F06 In-App Notifications (N1–N9) & Organizer Follow | Ngô Trung Nghĩa | 13/12/2026 | In Progress | 75% | Transactional `NotificationService.record_outcome` integrated with DB tx |
| 1.5.5 Frontend Foundation (Auth, API client, Layout) & Core Screens (SCR-01–SCR-05) | Hoàng Anh Quân / Phạm Nhựt Anh | 13/12/2026 | In Progress | 65% | React 18 + Vite + Tailwind setup; SCR-01, SCR-02, SCR-04 in progress |

## Plan for Next Week

| WBS / Task | Owner | Planned finish |
| --- | --- | --- |
| Complete `SqlAlchemyEventRepository`, real DI wiring for `events/router.py`, and F12-A/B Feedback & Q&A | Lưu Trọng Nghĩa | 20/12/2026 |
| Complete F01-EXT Lockout, F09a Student To-Do, CH-802 RBAC Matrix & CH-807 OWASP/CORS review | Nguyễn Trường Sơn | 20/12/2026 |
| Complete F06-EXT Email Notifications, Attendance/Statistics & Final Presentation Slides (CH-904) | Ngô Trung Nghĩa | 21/12/2026 |
| Complete remaining UI screens (SCR-03, SCR-06–SCR-14), Vite `/api` proxy & Playwright E2E (CH-803) | Phạm Nhựt Anh / Hoàng Anh Quân | 21/12/2026 |
| Execute full QA regression, k6 performance benchmark (CH-804) & finalize PA5 report | All Members | 21/12/2026 |

## Issues and Risks

| ID | Description | Impact | Action | Owner | Due |
| --- | --- | --- | --- | --- | --- |
| I-01 | JSON naming mismatch (`camelCase` vs `snake_case`) between BE Events and FE | Medium — blocks FE/BE integration | Standardize Pydantic v2 `camelCase` DTOs across all routers (#110) | Lưu Trọng Nghĩa | 15/12/2026 |
| I-02 | Frontend dev server missing `/api` proxy to FastAPI `127.0.0.1:8000` | High — FE cannot call local API | Configure Vite proxy in `vite.config.ts` and document in `README.md` | Phạm Nhựt Anh | 18/12/2026 |
| R-01 | Cloud deployment (Vercel/Render/Neon) setup time vs. local verification | Medium — schedule risk for PA5 | Agree with Lead (#67) to prioritize full local reproducible Docker + PostgreSQL 15 acceptance | Lưu Trọng Nghĩa | 18/12/2026 |

## Meeting Minutes

| Member | Present | Done since last meeting | Next | Blockers |
| --- | --- | --- | --- | --- |
| Lưu Trọng Nghĩa | Yes | Implemented Events/Tags services, schemas, `#tag` search, `AppError` standardization, created #108–#111 | Implement `SqlAlchemyEventRepository`, unit tests, DI wiring | Waiting on Auth/Notification DI signatures (#99, #111) |
| Ngô Trung Nghĩa | Yes | Implemented Notifications service & F04/F05 integration hooks | Complete F06-EXT email notifications & statistics | None |
| Nguyễn Trường Sơn | Yes | Completed Phase 0, CI/CD, Migrations 0001–0003, F01 Auth & F07 Admin accounts | Implement F09a To-Do, F01-EXT Lockout, RBAC matrix & security review | None |
| Hoàng Anh Quân | Yes | Bootstrapped React + Vite + Tailwind, AuthContext, Login/Register UI | Build Discovery, Event Editor & Organizer/Admin screens | Waiting on finalized Events API contract (#110) |
| Phạm Nhựt Anh | Yes | Set up Vitest & Playwright QA harness, reviewed PRs & traceability | Build SCR-04/05/06/07/08/10/11/12 UI & run CH-803/CH-804 QA | Waiting on FE/BE proxy & full routes |

## Metrics

| Metric | This week | Total |
| --- | --- | --- |
| Tasks completed | 18 | 62 |
| Commits | 74 | 168 |
| Pull requests merged / reviewed | 28 | 54 |
| Open defects (PA5) | 4 | 4 |
