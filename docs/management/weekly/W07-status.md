# Weekly Status Report — W07

> **Course:** Introduction to Software Engineering — Software Engineering Department, FIT, HCMUS  
> **Format:** Aligned with `docs/template/WeeklyStatusReport.docx`

## Report Information

| Item | Value |
| --- | --- |
| Team | CampusHub (T07) |
| Week | Week 7 (16/11 – 22/11/2026) |
| Date of meeting | Saturday, 21 November 2026 (7:00 PM – Google Meet) |
| Final review deadline | Monday, 23 November 2026 (12:00 PM) |
| Current phase / PA | PA3 – Software Design (SDD) – Finalization |
| Prepared by | Lưu Trọng Nghĩa (24127463 – Team Lead) |
| Overall status | Green (on track) |

## Task Status

| WBS / Task | Owner | Planned finish | Status | % done | Notes |
| --- | --- | --- | --- | --- | --- |
| 1.3.1 & 1.3.3 Final C4 Diagrams, ADR-001–005 & Class Specs | Ngô Trung Nghĩa | 21/11/2026 | Done | 100% | Resolved mssv additive model & invalidatedAt |
| 1.3.2 & 1.3.4 Sequence Diagrams (SD-01–05) & State Machines | Nguyễn Trường Sơn | 21/11/2026 | Done | 100% | Verified 100% message-to-operation match |
| 1.3.5 PostgreSQL 3NF ERD (16 tables) & Partial Indexes | Nguyễn Trường Sơn | 21/11/2026 | Done | 100% | Split notification_messages & notifications |
| 1.3.6 Screen Flow, Screen Specs & Accessibility Checklist | Hoàng Anh Quân | 21/11/2026 | Done | 100% | SCR-01–SCR-14 documented |
| 1.3.7 Traceability Matrix (76 rows), PA2 Change Log & AI Log | Phạm Nhựt Anh / Lưu Trọng Nghĩa | 22/11/2026 | Done | 100% | Logged gaps G-01–G-07 for PA4/PA5 |

## Plan for Next Week

| WBS / Task | Owner | Planned finish |
| --- | --- | --- |
| 1.4.1 (SCRUM-68, 75, 79) Master Test Plan (Sec 2.1–2.5) | Phạm Nhựt Anh | 28/11/2026 |
| 1.4.1 (SCRUM-72, 80, 81) Entry/Exit Criteria, Defect Mgmt & Risks (2.6–2.9) | Lưu Trọng Nghĩa | 28/11/2026 |
| 1.4.2 (SCRUM-73, 74, 76) EP, BVA, Decision Tables (DT-1–DT-8) & F01–F03 TCs | Ngô Trung Nghĩa | 30/11/2026 |
| 1.4.3 (SCRUM-69, 70, 77) Unit/Int. Strategy, Fixtures & F04–F05 TCs | Nguyễn Trường Sơn | 30/11/2026 |

## Issues and Risks

| ID | Description | Impact | Action | Owner | Due |
| --- | --- | --- | --- | --- | --- |
| G-01–G-06 | Open UI/read-contract synchronization items noted in PA3 §7.4 | Medium | Track as testable requirements & defect checks in PA4 | Phạm Nhựt Anh | PA4 |
| G-05 | External 5-min webhook trigger needs live verification | Medium | Schedule live verification test cases (TC-26, TC-115) in PA4 | Nguyễn Trường Sơn | PA4/PA5 |

## Meeting Minutes

| Member | Present | Done since last meeting | Next | Blockers |
| --- | --- | --- | --- | --- |
| Lưu Trọng Nghĩa | Yes | Finalized PA3 Sec 1–2, 8–9 | PA4 Sec 2.6–2.9 | None |
| Ngô Trung Nghĩa | Yes | Completed C4, ADRs & Domain Classes | PA4 Sec 3.1–3.2 & F01–F03 TCs | None |
| Nguyễn Trường Sơn | Yes | Completed Sequence, State & 3NF ERD | PA4 Sec 2.2, 2.5 & F04–F05 TCs | None |
| Hoàng Anh Quân | Yes | Completed UI Design (Sec 6) | PA4 Sec 2.3 UI & F06–F07 TCs | None |
| Phạm Nhựt Anh | Yes | Completed RTM Update (Sec 7) & Audit | PA4 Sec 2.1–2.5, 4.1, 5 | None |

## Metrics

| Metric | This week | Total |
| --- | --- | --- |
| Tasks completed | 5 | 23 |
| Commits | 2 in this repository (originally reported 20) | 2 |
| Pull requests merged / reviewed | 0 / 0 in this repository (originally reported 7 / 7) | 0 / 0 |
| Open defects (PA5) | 0 | 0 |

## Revision Note

Revised on 22/12/2026 (CH-906, #271) from repository evidence and the Team Lead's confirmations. It is not a new meeting record, and members have not individually confirmed it. The earlier text is in commit `226e000`.

- Tasks completed = rows marked Done in the Task Status table.
- Open defects: there is no per-week list of defect IDs; defects are tracked in GitHub Issues.
- Commits = non-merge commits on `main` by members (Dependabot excluded), grouped by author date (UTC+7), measured on 22/12/2026 at `51b855d`. Totals count from repository creation (19/11/2026).
- Pull requests = member pull requests merged into `main`; Dependabot is listed separately. "Reviewed" means another member left a review or comment; it is not a formal approval. PA5 §2.3 counts merges into any branch, so its figures differ.
- This report was standardised on 21/12/2026 from the draft template (confirmed by the Team Lead in #271).
