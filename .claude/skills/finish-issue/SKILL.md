---
name: finish-issue
description: Kết thúc một issue CampusHub (kiểm chứng, tự rà, mở PR).
disable-model-invocation: true
argument-hint: <số issue GitHub>
---

Làm bước 5–7 và 10 của `docs/process/issue-workflow.md` cho issue $ARGUMENTS. Lệnh kiểm chứng ở `AGENTS.md` mục 7.

```bash
gh pr create --base main      # điền theo .github/pull_request_template.md
gh pr checks --watch
```
