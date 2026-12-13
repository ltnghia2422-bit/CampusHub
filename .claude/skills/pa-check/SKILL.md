---
name: pa-check
description: Đối chiếu một yêu cầu, thiết kế hoặc đoạn code CampusHub với PA2, PA3, PA4 khi nghi mâu thuẫn hoặc thiếu.
argument-hint: <mã FR/UC/SCR hoặc mô tả>
---

Đối chiếu $ARGUMENTS theo thứ tự nguồn ở `AGENTS.md` mục 2. Có lệch hoặc thiếu thì làm theo `docs/process/blocker-protocol.md`.

```bash
pdftotext -layout -enc UTF-8 docs/PA2-SoftwareRequirementsSpecification.pdf - | grep -n "<mã>"
pdftotext -layout -enc UTF-8 docs/PA3-SoftwareDesign.docx.pdf - | grep -n "<mã>"
```
