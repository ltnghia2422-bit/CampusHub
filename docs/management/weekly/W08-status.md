# Weekly Status Report — W08

> **Course:** Introduction to Software Engineering — Software Engineering Department, FIT, HCMUS  
> **Format:** Aligned with `docs/template/WeeklyStatusReport.docx`

## Report Information

| Item | Value |
| --- | --- |
| Team | CampusHub (T07) |
| Week | Week 8 (23/11 – 29/11/2026) |
| Date of meeting | Saturday, 28 November 2026 (7:00 PM – Google Meet) |
| Final review deadline | Monday, 30 November 2026 (12:00 PM) |
| Current phase / PA | PA4 – Test Plan & Test Cases |
| Prepared by | Lưu Trọng Nghĩa (24127463 – Team Lead) |
| Overall status | Green (on track) |

## Task Status

| WBS / Task | Owner | Planned finish | Status | % done | Notes |
| --- | --- | --- | --- | --- | --- |
| 1.4.1 (SCRUM-68, 75, 79) Test Plan (2.1–2.5), Catalogue (4.1) & RTM (5) | Phạm Nhựt Anh | 30/11/2026 | Done | 100% | 114 parent TCs (TC-01–TC-115, excl. TC-44) |
| 1.4.1 (SCRUM-72, 80, 81) Entry/Exit Criteria, Defect Mgmt, Schedule & Risks (2.6–2.9) | Lưu Trọng Nghĩa | 30/11/2026 | Done | 100% | Standardized severity, P1–P4 & defect lifecycle |
| 1.4.2 (SCRUM-73, 74, 76) EP/BVA (§3.1), DT-1–DT-8 (§3.2) & F01–F03 TCs | Ngô Trung Nghĩa | 30/11/2026 | Done | 100% | 44 parent TCs specified for F01–F03 |
| 1.4.3 (SCRUM-69, 70, 77) Unit/Int. Strategy (§2.2), Fixtures (§2.5) & F04–F05 TCs | Nguyễn Trường Sơn | 30/11/2026 | Done | 100% | 19 specs (incl. TC-24-A/B, TC-60 barrier race) |
| 1.4.3 (SCRUM-71, 78) Usability/UI paragraph (§2.3) & F06–F07 TCs | Hoàng Anh Quân | 30/11/2026 | Done | 100% | 17 specs for F06/F07 & P07 notice rules |

## Plan for Next Week

| WBS / Task | Owner | Planned finish |
| --- | --- | --- |
| 1.5.1 Core DB Migrations (16 tables) & Auth/RBAC Module (F01) | Nguyễn Trường Sơn | PA5 (Week 9) |
| 1.5.2 Event Discovery, Search & Lifecycle CRUD (F02–F03) | Lưu Trọng Nghĩa | PA5 (Week 9) |
| 1.5.4 In-App Notifications (F06) & Admin Moderation (F07) | Ngô Trung Nghĩa | PA5 (Week 9) |
| 1.5.5 Frontend UI Integration, Responsive Polish & Static Lint | Hoàng Anh Quân | PA5 (Week 10) |
| 1.5.6 Unit Test Suite (pytest) & Playwright E2E Automation | Phạm Nhựt Anh | PA5 (Week 10) |

## Issues and Risks

| ID | Description | Impact | Action | Owner | Due |
| --- | --- | --- | --- | --- | --- |
| R-01 | Render Free tier cold starts / idle suspension during k6 and S-72h tests | High | Enforce 60s warm-up (P04) & verify ADR-005 5-min webhook trigger | Nguyễn Trường Sơn | PA5 |
| R-02 | SQLite cannot verify PostgreSQL row locking | Critical | Strictly prohibit SQLite for integration steps I-1 to I-5; use PostgreSQL 15 | Nguyễn Trường Sơn | PA5 |

## Meeting Minutes

| Member | Present | Done since last meeting | Next | Blockers |
| --- | --- | --- | --- | --- |
| Lưu Trọng Nghĩa | Yes | Completed SCRUM-72, 80, 81 (PA4 §2.6–2.9) | Lead PA5 Event CRUD & Retrospective | None |
| Ngô Trung Nghĩa | Yes | Completed SCRUM-73, 74, 76 (§3.1–3.2, F01–F03 TCs) | PA5 F06–F07 Implementation | None |
| Nguyễn Trường Sơn | Yes | Completed SCRUM-69, 70, 77 (§2.2, §2.5, F04–F05 TCs) | PA5 DB, Auth & Registration | None |
| Hoàng Anh Quân | Yes | Completed SCRUM-71, 78 (§2.3 UI, F06–F07 TCs) | PA5 Deployment & UI Polish | None |
| Phạm Nhựt Anh | Yes | Completed SCRUM-68, 75, 79 (§2.1–2.5, 4.1, 5) | PA5 Test Execution, Coverage & E2E | None |

## Metrics

| Metric | This week | Total |
| --- | --- | --- |
| Tasks completed | 5 | 28 |
| Commits | 0 in this repository (originally reported 24) | 2 |
| Pull requests merged / reviewed | 0 / 0 in this repository (originally reported 8 / 8) | 0 / 0 |
| Open defects (PA5) | 0 | 0 |

## Revision Note

Revised on 22/12/2026 (CH-906, #271) from repository evidence and the Team Lead's confirmations. It is not a new meeting record, and members have not individually confirmed it. The earlier text is in commit `226e000`.

- Tasks completed = rows marked Done in the Task Status table.
- Open defects: there is no per-week list of defect IDs; defects are tracked in GitHub Issues.
- Commits = non-merge commits on `main` by members (Dependabot excluded), grouped by author date (UTC+7), measured on 22/12/2026 at `51b855d`. Totals count from repository creation (19/11/2026).
- Pull requests = member pull requests merged into `main`; Dependabot is listed separately. "Reviewed" means another member left a review or comment; it is not a formal approval. PA5 §2.3 counts merges into any branch, so its figures differ.
- This report was standardised on 21/12/2026 from the draft template (confirmed by the Team Lead in #271).
