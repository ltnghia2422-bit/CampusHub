#!/usr/bin/env python3
"""Print project status from docs/STATUS.md and GitHub (needs `gh auth login`)."""

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO = "ltnghia2422-bit/CampusHub"
STATUS_FILE = Path(__file__).resolve().parent.parent / "docs" / "STATUS.md"
ID_PATTERN = re.compile(r"^\[(CH-\d+[a-z]?|P0-\d+)\]")


def gh_json(*args: str) -> list:
    result = subprocess.run(
        ["gh", *args], capture_output=True, text=True, encoding="utf-8", check=False
    )
    if result.returncode:
        sys.exit(f"Lỗi gh: {result.stderr.strip()}")
    return json.loads(result.stdout)


def dependency_ids(text: str) -> tuple[list[str], list[str]]:
    """Parse '001,002', 'P0-02..07,CH-004' or 'M3 xong' into (issue ids, milestones)."""
    ids: list[str] = []
    milestones: list[str] = []
    for token in (part.strip() for part in text.split(",")):
        if milestone := re.match(r"^(M\d)\b", token):
            milestones.append(milestone.group(1))
        elif span := re.match(r"^P0-(\d+)\.\.(\d+)$", token):
            first, last = int(span.group(1)), int(span.group(2))
            ids += [f"P0-{n:02d}" for n in range(first, last + 1)]
        elif single := re.match(r"^(?:CH-)?(\d{3}[a-z]?)$", token):
            ids.append(f"CH-{single.group(1)}")
        elif re.match(r"^P0-\d+$", token):
            ids.append(token)
    return ids, milestones


def backlog_id(title: str) -> str:
    match = ID_PATTERN.match(title)
    return match.group(1) if match else ""


def labels(issue: dict) -> set[str]:
    return {label["name"] for label in issue["labels"]}


def milestone_code(issue: dict) -> str:
    return (issue.get("milestone") or {}).get("title", "").split(" ")[0]


def completed(issue: dict) -> bool:
    return issue["state"] == "CLOSED" and issue.get("stateReason") == "COMPLETED"


def ready_issues(issues: list[dict]) -> list[dict]:
    done_ids = {backlog_id(i["title"]) for i in issues if completed(i)}
    known = {milestone_code(i) for i in issues}
    unfinished = {milestone_code(i) for i in issues if not completed(i)}
    done_milestones = known - unfinished - {""}
    ready = []
    for issue in issues:
        if issue["state"] != "OPEN" or "blocked" in labels(issue):
            continue
        match = re.search(r"Phụ thuộc:\**\s*([^\n]*)", issue["body"] or "")
        ids, milestones = dependency_ids(match.group(1) if match else "")
        if set(ids) <= done_ids and set(milestones) <= done_milestones:
            ready.append(issue)
    return sorted(ready, key=lambda i: (milestone_code(i), i["number"]))


def ci_state(pull_request: dict) -> str:
    checks = pull_request.get("statusCheckRollup") or []
    if not checks:
        return "chưa có CI"
    results = [c.get("conclusion") or c.get("state") or "" for c in checks]
    if any(r in {"FAILURE", "ERROR", "CANCELLED", "TIMED_OUT"} for r in results):
        return "CI đỏ"
    if any(r in {"", "PENDING", "EXPECTED"} for r in results):
        return "CI đang chạy"
    return "CI xanh"


def print_progress(heading: str, issues: list[dict], keys) -> None:
    total: Counter = Counter()
    done: Counter = Counter()
    skipped: Counter = Counter()
    for issue in issues:
        for key in keys(issue):
            total[key] += 1
            done[key] += completed(issue)
            if issue["state"] == "CLOSED" and issue.get("stateReason") == "NOT_PLANNED":
                skipped[key] += 1
    print(f"\n{heading}")
    for key in sorted(total):
        print(
            f"  {key}: {done[key]}/{total[key]} hoàn thành, {skipped[key]} đóng không làm"
        )


def main() -> None:
    stage = "không rõ (thiếu docs/STATUS.md)"
    if STATUS_FILE.exists():
        match = re.search(
            r"Giai đoạn:\**\s*(.+)", STATUS_FILE.read_text(encoding="utf-8")
        )
        stage = match.group(1) if match else stage
    print(f"Giai đoạn: {stage}")

    issues = gh_json(
        "issue", "list", "-R", REPO, "--state", "all", "--limit", "500",
        "--json", "number,title,state,stateReason,labels,milestone,body",
    )  # fmt: skip
    print_progress(
        "Theo milestone:",
        issues,
        lambda i: [i["milestone"]["title"]] if i.get("milestone") else [],
    )
    print_progress(
        "Theo epic:", issues, lambda i: [n for n in labels(i) if n.startswith("epic:")]
    )

    print(
        "COMPLETED chỉ là trạng thái issue. Kiểm tra Acceptance Criteria qua PR và CI."
    )

    blocked = [i for i in issues if i["state"] == "OPEN" and "blocked" in labels(i)]
    print("\nIssue bị chặn:")
    for issue in blocked:
        print(f"  #{issue['number']} {issue['title']}")
    if not blocked:
        print("  không có")

    pull_requests = gh_json(
        "pr", "list", "-R", REPO, "--json", "number,title,statusCheckRollup"
    )
    print("\nPR đang mở:")
    for pull_request in pull_requests:
        print(
            f"  #{pull_request['number']} [{ci_state(pull_request)}] {pull_request['title']}"
        )
    if not pull_requests:
        print("  không có")

    print("\nViệc kế tiếp (phụ thuộc đã hoàn thành):")
    for issue in ready_issues(issues)[:10]:
        print(f"  #{issue['number']} {issue['title']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
