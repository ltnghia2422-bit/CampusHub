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
| 1.5.1 F01 Auth & account administration (#141, #145–#151), CH-010 seed data (#148), CH-604 release-tick workflow (#156, #207) | Nguyễn Trường Sơn | — | Done | 100% | Merged 16–20/12; the CH-604 schedule stays disabled until deployment secrets exist |
| 1.5.3 F04–F05 Registrations, F08 Statistics & Attendance | Phạm Nhựt Anh | — | Done | 100% | Registration routes, release task and attendance/statistics (#128–#130, #144, #154); written from 13/12, merged from 15/12 |
| 1.5.4 F06 Notifications & Follow, F07 Admin reviews | Ngô Trung Nghĩa | — | Done | 100% | #158, #159, #170; written and merged 19/12 |
| 1.5.6 Extensions: F01-EXT Lockout (`0008`), F09a Student To-Do (`0006`) & F06-EXT Email (`0005`) | Nguyễn Trường Sơn / Ngô Trung Nghĩa | 20/12/2026 | Done | 100% | F01-EXT (#209) and F09-A (#183, #208) by Nguyễn Trường Sơn; F06-EXT (#193) by Ngô Trung Nghĩa; merged 20/12. Optional extensions isolated from core MVP F01–F07 |
| 1.5.7 Full Frontend UI (SCR-01–SCR-14, Campus Home, Todos, Vite `/api` Proxy) | Phạm Nhựt Anh / Hoàng Anh Quân | 21/12/2026 | Done | 100% | 10/14 screens at 050c75c (21/12 17:45); SCR-10–12 and SCR-14 reached main by 21/12 20:34 (#244, #253); the UC-03 request page merged 22/12 (#261). Phạm Nhựt Anh wrote SCR-03, 06–12; Hoàng Anh Quân wrote SCR-01, 02, 05, 13, 14 and shared SCR-04. 117 Vitest passed at 050c75c; CH-803 covers 360 and 1366 (768 to be confirmed) |
| 1.6.1 System Testing: Backend (994+ pytest, 94% cov), Playwright E2E (42/42), k6 P95, OWASP/CORS | Nguyễn Trường Sơn / Phạm Nhựt Anh | 21/12/2026 | In Progress | — | Automated tests passed: 1,007 pytest (2 skipped, 05e6afe), 117 Vitest (050c75c), CH-803 CI 28/28 (050c75c), 42/42 local on an earlier commit; 94% coverage (2644085); CodeQL and npm audit clean; k6 run on a developer machine, not profile P01. Acceptance not performed, no release sign-off; open Critical/High count not verified |
| 1.6.2 Documentation, AI-LOG Standardization (AI-001–AI-121), Weekly Reports & PA5 Retrospective | Lưu Trọng Nghĩa / All Members | 21/12/2026 | Done | 100% | `README.md` run guide fixed, `AI-LOG.md` consolidated, `Q5_PA5.pdf` & slides ready |
| 1.6.2 Cross-member pull request review (comments, not formal approvals) | All Members | — | Done | — | PRs with a review or comment by a non-author, 14–21/12: Nguyễn Trường Sơn 15, Phạm Nhựt Anh 9, Ngô Trung Nghĩa 4, Lưu Trọng Nghĩa 2 (approvals), Hoàng Anh Quân 1 |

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
| Ngô Trung Nghĩa | Yes | Finished F06/F07, F06-EXT email notifications and the `CampusHub-PA1-PA5-Showcase.pptx` deck (19 slides) | Final presentation rehearsal | None |
| Nguyễn Trường Sơn | Yes | Finished F01, CH-010 seed, CH-604 workflow, F01-EXT Lockout, F09a To-Do, CH-802 RBAC matrix, CH-807 OWASP/CORS, PA4/PA5 report parts and peer reviews | Final demo rehearsal | None |
| Hoàng Anh Quân | Yes | Completed SCR-01, 02, 05, 13, 14, SCR-04 actions, follow and notice forms, role-based navigation | Final demo rehearsal | None |
| Phạm Nhựt Anh | Yes | Finished F04/F05, F08 attendance/statistics, SCR-03 and SCR-06–12, UI polish, Vite proxy fix, Playwright 42/42 E2E (CH-803), k6 P95 pool fix (CH-804) | Final demo rehearsal | None |

## Metrics

| Metric | This week | Total |
| --- | --- | --- |
| Tasks completed | 8 (originally reported 34) | 37 |
| Commits | 174 on main, non-merge (originally reported 112) | 222 |
| Pull requests merged / reviewed | 78 / 21, plus 10 Dependabot (originally reported 46 / 100) | 83 / 22 |
| Open defects (PA5) | 0 (as reported; no per-week defect list) | 0 (as reported) |

## Revision Note

Revised on 22/12/2026 (CH-906, #271) from repository evidence and the Team Lead's confirmations. It is not a new meeting record, and members have not individually confirmed it. The earlier text is in commit `226e000`.

- Tasks completed = rows marked Done in the Task Status table.
- Open defects: there is no per-week list of defect IDs; defects are tracked in GitHub Issues.
- Commits = non-merge commits on `main` by members (Dependabot excluded), grouped by author date (UTC+7), measured on 22/12/2026 at `51b855d`. Totals count from repository creation (19/11/2026).
- Pull requests = member pull requests merged into `main`; Dependabot is listed separately. "Reviewed" means another member left a review or comment; it is not a formal approval. PA5 §2.3 counts merges into any branch, so its figures differ.
- The meeting was held on 19/12; progress is updated to the end of 21/12, before submission. Work merged later is dated explicitly.
