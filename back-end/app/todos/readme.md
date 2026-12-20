# todos (F09-A, optional extension)

Personal to-do items of a Student, grouped by academic year and term (PA2 FR-57, Could).
Outside the MVP and not allocated in PA3/PA4: see change request #180 and issue #182.

- `router.py` validates and delegates; `service.py` holds the rules; `repository.py` is the only place that touches the database.
- Only an Active account with an MSSV may use it, checked on every request through `IdentityService` (ADR-003).
- An item is reachable only by its owner (`user_id` is part of every query; other users get 404).
- `relatedEventId` (FR-57.1) must point to a Published event when set or changed.
- Remove `todos_router` from `app/main.py` to disable the feature; no MVP module depends on it.
