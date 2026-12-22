# Weekly Status Report — W06

> **Course:** Introduction to Software Engineering — Software Engineering Department, FIT, HCMUS  
> **Format:** Aligned with `docs/template/WeeklyStatusReport.docx`

## Report Information

| Item | Value |
| --- | --- |
| Team | CampusHub (T07) |
| Week | Week 6 (09/11 – 15/11/2026) |
| Date of meeting | Saturday, 14 November 2026 (7:00 PM – Google Meet) |
| Final review deadline | Monday, 16 November 2026 (12:00 PM) |
| Current phase / PA | PA3 – Software Design (SDD) |
| Prepared by | Lưu Trọng Nghĩa (24127463 – Team Lead) |
| Overall status | Green (on track) |

## Task Status

| WBS / Task | Owner | Planned finish | Status | % done | Notes |
| --- | --- | --- | --- | --- | --- |
| PA3 Sec 1–2: Member Contribution & Design Goals/Constraints | Lưu Trọng Nghĩa | 14/11/2026 | Done | 100% | Aligned with NFR-01–NFR-08 & D01–D07 |
| 1.3.1 Architectural Design (C4 L1–L3, Deployment) & ADRs | Ngô Trung Nghĩa | 15/11/2026 | In Progress | 85% | Layered modular monolith (CMP-01..07) & ADR-001–005 |
| 1.3.2 & 1.3.3 Domain Model, Class Diagram & Core Class Specs | Ngô Trung Nghĩa / Nguyễn Trường Sơn | 16/11/2026 | In Progress | 75% | 8 core classes drafted with invariants |
| 1.3.5 PostgreSQL Data Design (ERD, Schema Dictionary, 3NF) | Nguyễn Trường Sơn | 16/11/2026 | In Progress | 70% | 16 tables normalized to 3NF |
| 1.3.6 & 1.3.7 UI Screen Specs & Traceability Matrix Update | Hoàng Anh Quân / Phạm Nhựt Anh | 18/11/2026 | In Progress | 60% | Mapping FR/NFR to CMP/Class/DB tables |

## Plan for Next Week

| WBS / Task | Owner | Planned finish |
| --- | --- | --- |
| 1.3.4 Sequence Diagrams (SD-01–SD-05) & State Machine Diagrams | Nguyễn Trường Sơn | 21/11/2026 |
| 1.3.5 Finalize ERD, Partial Unique Indexes & FIFO Indexes | Nguyễn Trường Sơn | 21/11/2026 |
| 1.3.6 Complete Screen Flow, Specs & Accessibility Checklist | Hoàng Anh Quân | 21/11/2026 |
| 1.3.7 Complete RTM Update, PA2 Change Log & 48h Peer Audit | Phạm Nhựt Anh / Lưu Trọng Nghĩa | 22/11/2026 |

## Issues and Risks

| ID | Description | Impact | Action | Owner | Due |
| --- | --- | --- | --- | --- | --- |
| R6 | Render Free tier suspends idle services, impacting S-72h scheduled FIFO release | High | Propose ADR-005: startup catch-up + 5-min secret-protected webhook trigger | Ngô Trung Nghĩa | 21/11/2026 |
| R4 | Race conditions on capacity and duplicate notifications during retries | High | Add SELECT ... FOR UPDATE event-row locking (ADR-002) & unique outcome_key | Nguyễn Trường Sơn | 21/11/2026 |

## Meeting Minutes

| Member | Present | Done since last meeting | Next | Blockers |
| --- | --- | --- | --- | --- |
| Lưu Trọng Nghĩa | Yes | Completed PA3 Sec 1–2 | Coordinate Sec 8–9 & final merge | None |
| Ngô Trung Nghĩa | Yes | Drafted C4 L1–L3, ADR-001–005 & Domain Model | Finalize Class Specs & Sec 7 audit | None |
| Nguyễn Trường Sơn | Yes | Started Service Contracts & ERD | Sequence/State diagrams & Indexes | None |
| Hoàng Anh Quân | Yes | Started UI Screen List & Specs | Accessibility Checklist & Sec 6 | None |
| Phạm Nhựt Anh | Yes | Started Traceability Update (Sec 7) | Finalize RTM & SDD review | None |

## Metrics

| Metric | This week | Total |
| --- | --- | --- |
| Tasks completed | 1 | 18 |
| Commits | 16 (source to be confirmed) | 74 (source to be confirmed) |
| Pull requests merged / reviewed | 5 / 5 (source to be confirmed) | 21 / 21 (source to be confirmed) |
| Open defects (PA5) | 0 | 0 |

## Revision Note (draft)

Draft corrected on 22/12/2026 from repository evidence (issues, pull requests, commits, PA documents). It is not a new meeting record and has not been confirmed by the Lead or the members. The original text is in commit `226e000`.
