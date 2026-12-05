#!/usr/bin/env python3
"""Check a pull request description and changed files (runs in CI).

Reads the PR from GITHUB_EVENT_PATH; changed files come from `git diff base...head`.
"""

import json
import os
import re
import subprocess
import sys

CODE_PREFIXES = ("back-end/", "front-end/", "scripts/", "e2e/", ".github/", ".claude/")
AI_LOG = "docs/ai-usage/AI-LOG.md"
EXEMPT_AUTHORS = {"dependabot[bot]"}


def section(body: str, title: str) -> str:
    match = re.search(rf"^## {re.escape(title)}[^\n]*\n(.*?)(?=^## |\Z)", body, re.M | re.S)
    return match.group(1) if match else ""


def has_evidence_row(body: str) -> bool:
    rows = [line for line in section(body, "Bằng chứng").splitlines() if line.startswith("|")]
    # rows[0] is the header and rows[1] the separator.
    return any(row.replace("|", "").strip() for row in rows[2:])


def problems(body: str, changed: list[str]) -> list[str]:
    body = re.sub(r"<!--.*?-->", "", body.replace("\r\n", "\n"), flags=re.S)
    found = []
    if not re.search(r"\b(close[sd]?|fix(es|ed)?|resolve[sd]?)\s+#\d+", body, re.I):
        found.append("Thiếu `Closes #<số issue>`.")
    if not re.search(r"^[-*\s]*FR/UC[^:\n]*:[ \t]*\S", body, re.M):
        found.append("Thiếu dòng `FR/UC: ...` (không áp dụng thì ghi rõ lý do).")
    if not has_evidence_row(body):
        found.append("Mục `## Bằng chứng` cần bảng có ít nhất một dòng đã điền.")
    touches_code = any(path.startswith(CODE_PREFIXES) for path in changed)
    if touches_code and AI_LOG not in changed:
        found.append(f"Có đổi mã nhưng chưa cập nhật {AI_LOG}.")
    return found


def changed_files(base: str, head: str) -> list[str]:
    output = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...{head}"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    ).stdout
    return output.splitlines()


def main() -> int:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not event_path:
        print("GITHUB_EVENT_PATH chưa đặt; script này chạy trong CI.", file=sys.stderr)
        return 2
    with open(event_path, encoding="utf-8") as handle:
        pull_request = json.load(handle)["pull_request"]
    if pull_request["user"]["login"] in EXEMPT_AUTHORS:
        print("Bỏ qua PR tự động.")
        return 0
    files = changed_files(pull_request["base"]["sha"], pull_request["head"]["sha"])
    found = problems(pull_request.get("body") or "", files)
    for item in found:
        print(f"::error::{item}")
    print("PR hợp lệ." if not found else f"{len(found)} lỗi.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
