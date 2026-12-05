---
name: start-issue
description: Bắt đầu một issue CampusHub (đọc, tóm tắt, lập kế hoạch, tạo nhánh).
disable-model-invocation: true
argument-hint: <số issue GitHub>
---

Làm bước 1–4 của `docs/process/issue-workflow.md` cho issue $ARGUMENTS.

```bash
python scripts/status.py
gh issue view $ARGUMENTS --comments
git switch main && git pull --ff-only
```
