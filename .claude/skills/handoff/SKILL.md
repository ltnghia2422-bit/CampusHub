---
name: handoff
description: Viết comment bàn giao và cập nhật docs/STATUS.md cho một issue CampusHub.
disable-model-invocation: true
argument-hint: <số issue GitHub>
---

Theo `docs/process/handoff.md` cho issue $ARGUMENTS.

```bash
gh issue comment $ARGUMENTS --body-file <file>
python scripts/status.py
```
