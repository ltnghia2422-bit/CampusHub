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
| 1.5.0 Phase 0 Repo Setup, CI/CD, Alembic Migrations (0001–0003) & Core Models | Nguyễn Trường Sơn | 07/12/2026 | Done | 100% | FastAPI and React/Vite/Vitest skeletons, PostgreSQL 15 Docker, CI, migration 0001 (05/12, #80); migrations 0002–0003 written and merged 13/12 (#104); 16 core tables |
| 1.5.1 F01 Auth, RBAC, JWT Revocation & F07 Admin Account/MSSV Management | Nguyễn Trường Sơn | 11/12/2026 | In Progress | — | By 13/12: password hashing and JWT primitives merged (#105). IdentityService (#141) and auth/admin endpoints (#145–#151) were written and merged 16–18/12 |
| 1.5.2 F02–F03 Event Discovery, Lifecycle, Published Revisions & Tag CRUD | Lưu Trọng Nghĩa | 13/12/2026 | In Progress | 85% | Schemas, services, tag approval & `#tag` search done; DB repository & wiring next |
| 1.5.3 F04–F05 Registration, Row-Locking (`FOR UPDATE`), FIFO `S - 72h` Release | Phạm Nhựt Anh | 13/12/2026 | In Progress | — | Contracts proposed 12/12; registration, cancellation, history, roster and release code written 13/12 on feature branches, merged later |
| 1.5.4 F06 In-App Notifications (N1–N9) & Organizer Follow | Ngô Trung Nghĩa | 13/12/2026 | In Progress | — | Transaction contract raised in #99 (12/12). No notification code on any pushed branch by 13/12; implementation commits are dated 19/12 (#158, #159) (to be confirmed) |
| 1.5.5 Frontend Foundation (Auth, API client, Layout) & Core Screens (SCR-01–SCR-05) | Hoàng Anh Quân / Phạm Nhựt Anh | 13/12/2026 | In Progress | — | React/Vite/Tailwind/Vitest skeleton by Nguyễn Trường Sơn (05/12, #80). No SCR screen on any pushed branch by 13/12 (to be confirmed) |

## Plan for Next Week

| WBS / Task | Owner | Planned finish |
| --- | --- | --- |
| Complete `SqlAlchemyEventRepository`, real DI wiring for `events/router.py`, and F12-A/B Feedback & Q&A | Lưu Trọng Nghĩa | 20/12/2026 |
| Complete F01-EXT Lockout, F09a Student To-Do, CH-802 RBAC Matrix & CH-807 OWASP/CORS review | Nguyễn Trường Sơn | 20/12/2026 |
| Complete F06-EXT Email Notifications, Attendance/Statistics & Final Presentation Slides (CH-904) | Ngô Trung Nghĩa | 21/12/2026 |
| Complete remaining UI screens (SCR-03, SCR-06–SCR-14), Vite `/api` proxy & Playwright E2E (CH-803) | Phạm Nhựt Anh / Hoàng Anh Quân | 21/12/2026 |
| Execute full QA regression, k6 performance benchmark (CH-804) & finalize PA5 report | All Members | 21/12/2026 |

> Attendance/Statistics is listed above under Ngô Trung Nghĩa as planned at the time. It was actually done by Phạm Nhựt Anh (#128, #129).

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
| Ngô Trung Nghĩa | Yes | Commented on PR #104; notification implementation not found in the repository for this period (to be confirmed) | Complete F06-EXT email notifications & statistics | None |
| Nguyễn Trường Sơn | Yes | Completed Phase 0 (backend and React skeletons), CI/CD, Migrations 0001–0003, password hashing and JWT primitives | Implement F09a To-Do, F01-EXT Lockout, RBAC matrix & security review | None |
| Hoàng Anh Quân | Yes | No commit in the repository before 18/12 (to be confirmed) | Build Discovery, Event Editor & Organizer/Admin screens | Waiting on finalized Events API contract (#110) |
| Phạm Nhựt Anh | Yes | Proposed F04/F05 contracts (#99, #101) and wrote registration code (12–13/12) | Build SCR-04/05/06/07/08/10/11/12 UI & run CH-803/CH-804 QA | Waiting on FE/BE proxy & full routes |

## Metrics

| Metric | This week | Total |
| --- | --- | --- |
| Tasks completed | 1 (originally reported 18) | 29 |
| Commits | 46 on main, non-merge (originally reported 74) | 48 |
| Pull requests merged / reviewed | 5 / 1, plus 10 Dependabot (originally reported 28 / 54) | 5 / 1 |
| Open defects (PA5) | 4 (as reported; no per-week defect list) | 4 (as reported) |

## Revision Note

Revised on 22/12/2026 (CH-906, #271) from repository evidence and the Team Lead's confirmations. It is not a new meeting record, and members have not individually confirmed it. The earlier text is in commit `226e000`.

- Tasks completed = rows marked Done in the Task Status table.
- Open defects: there is no per-week list of defect IDs; defects are tracked in GitHub Issues.
- Commits = non-merge commits on `main` by members (Dependabot excluded), grouped by author date (UTC+7), measured on 22/12/2026 at `51b855d`. Totals count from repository creation (19/11/2026).
- Pull requests = member pull requests merged into `main`; Dependabot is listed separately. "Reviewed" means another member left a review or comment; it is not a formal approval. PA5 §2.3 counts merges into any branch, so its figures differ.
- There is no report for 30/11 – 04/12/2026. The Team Lead attributes the calendar gaps to the mid-term break (#271).
