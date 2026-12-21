# Weekly Status Report — W10

> **Course:** Introduction to Software Engineering — Software Engineering Department, FIT, HCMUS  
> **Format:** Aligned with `docs/template/WeeklyStatusReport.docx`

## Report Information

| Item | Value |
| --- | --- |
| Team | CampusHub (T07) |
| Week | Week 10 (14/12 – 21/12/2026) |
| Date of meeting | Saturday, 19 December 2026 (7:00 PM – Google Meet) |
| Current phase / PA | PA5 – Implementation, Testing & Deployment (Finalization) |
| Prepared by | Lưu Trọng Nghĩa (24127463 – Team Lead) |
| Overall status | Green (on track for PA5 submission & Week 11 demo) |

## Task Status

| WBS / Task | Owner | Planned finish | Status | % done | Notes |
| --- | --- | --- | --- | --- | --- |
| 1.5.2 Events Repository, Real DI Wiring & F12-A/B Event Feedback & Q&A | Lưu Trọng Nghĩa | 20/12/2026 | Done | 100% | `SqlAlchemyEventRepository`, unit tests, migration `0007_event_feedback_qa` merged |
| 1.5.6 Extensions: F01-EXT Lockout (`0008`), F09a Student To-Do (`0006`) & F06-EXT Email (`0005`) | Nguyễn Trường Sơn / Ngô Trung Nghĩa | 20/12/2026 | Done | 100% | All optional extensions isolated from core MVP F01–F07 |
| 1.5.7 Full Frontend UI (SCR-01–SCR-14, Campus Home, Todos, Vite `/api` Proxy) | Phạm Nhựt Anh / Hoàng Anh Quân | 21/12/2026 | Done | 100% | 117/117 Vitest tests passing; responsive 360/768/1366 verified |
| 1.6.1 System Testing: Backend (994+ pytest, 94% cov), Playwright E2E (42/42), k6 P95, OWASP/CORS | Nguyễn Trường Sơn / Phạm Nhựt Anh | 21/12/2026 | Done | 100% | Zero open Critical/High defects; CodeQL 0 alerts; `npm audit` 0 |
| 1.6.2 Documentation, AI-LOG Standardization (AI-001–AI-121), Weekly Reports & PA5 Retrospective | Lưu Trọng Nghĩa / All Members | 21/12/2026 | Done | 100% | `README.md` run guide fixed, `AI-LOG.md` consolidated, `Q5_PA5.pdf` & slides ready |

## Plan for Next Week

| WBS / Task | Owner | Planned finish |
| --- | --- | --- |
| Final live demo dry-run (Student, Organizer, Admin flows on local Docker + PostgreSQL 15) | All Members | 23/12/2026 |
| Week 11 Final Presentation & Q&A using `CampusHub-PA1-PA5-Showcase.pptx` | All Members | Week 11 |

## Issues and Risks

| ID | Description | Impact | Action | Owner | Due |
| --- | --- | --- | --- | --- | --- |
| I-03 | `README.md` omitted mandatory `JWT_SECRET` (>=32 chars) update step | Medium — fresh setup fails on startup | Updated `README.md` with step-by-step `.env` + `JWT_SECRET` generation & troubleshooting | Lưu Trọng Nghĩa | 21/12/2026 (Closed) |
| I-04 | `AI-LOG.md` had out-of-order/custom IDs and missing `events/AI_Usage.md` entries | Low — auditability for PA5 rubric | Merged all entries into `docs/ai-usage/AI-LOG.md` and renumbered `AI-001`–`AI-121` | Lưu Trọng Nghĩa | 21/12/2026 (Closed) |
| R-02 | HTTPS/TLS (NFR-06 / TC-93) not verified due to local acceptance scope (#67) | Low — documented as PA5 deviation | Logged explicitly in PA5 Deviations & Security Review (`ch-807-security-review.md`) | Nguyễn Trường Sơn | 20/12/2026 (Closed) |

## Meeting Minutes

| Member | Present | Done since last meeting | Next | Blockers |
| --- | --- | --- | --- | --- |
| Lưu Trọng Nghĩa | Yes | Finished Events repo/DI, F12-A/B Feedback & Q&A, CR approvals, README fix, AI-LOG & Weekly Reports, PA5 Retrospective | Final demo rehearsal | None |
| Ngô Trung Nghĩa | Yes | Finished F06-EXT email notifications, Attendance/Stats, and 19-slide `CampusHub-PA1-PA5-Showcase.pptx` | Final presentation rehearsal | None |
| Nguyễn Trường Sơn | Yes | Finished F01-EXT Lockout, F09a To-Do, CH-802 RBAC matrix, CH-807 OWASP/CORS, PA4/PA5 reports | Final demo rehearsal | None |
| Hoàng Anh Quân | Yes | Completed UI styling, role-based navigation, and frontend components | Final demo rehearsal | None |
| Phạm Nhựt Anh | Yes | Completed SCR-03..12 UI polish, Vite proxy fix (#218), Playwright 42/42 E2E (CH-803), k6 P95 pool fix (CH-804) | Final demo rehearsal | None |

## Metrics

| Metric | This week | Total |
| --- | --- | --- |
| Tasks completed | 34 | 96 |
| Commits | 112 | 280 |
| Pull requests merged / reviewed | 46 | 100 |
| Open defects (PA5) | 0 | 0 |
