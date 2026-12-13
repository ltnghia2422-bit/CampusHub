#!/usr/bin/env python3
"""PreToolUse guard. Exit 2 blocks the tool call. A safety rail, not a sandbox."""

import json
import re
import shlex
import subprocess
import sys
from pathlib import PurePosixPath

EDIT_TOOLS = {"Edit", "Write", "NotebookEdit", "MultiEdit"}
SHELL_TOOLS = {"Bash", "PowerShell"}
BASELINE = re.compile(r"(^|/)docs/.*\.(pdf|docx)$", re.I)
FORCE_FLAG = re.compile(r"^(--force(-with-lease|-if-includes)?(=.*)?|-[a-zA-Z]*f[a-zA-Z]*|\+.+)$")


def check_path(path: str) -> str | None:
    posix = path.replace("\\", "/")
    name = PurePosixPath(posix).name.lower()
    if BASELINE.search(posix):
        return "File PA baseline trong docs/ không được sửa (docs/process/change-request.md)."
    if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
        return "Không ghi vào file .env; dùng .env.example."
    return None


def current_branch(cwd: str) -> str:
    result = subprocess.run(
        ["git", "-C", cwd, "branch", "--show-current"], capture_output=True, text=True, check=False
    )
    return result.stdout.strip()


def check_push(arguments: list[str], branch: str) -> str | None:
    if any(FORCE_FLAG.match(argument) for argument in arguments):
        return "Không force-push."
    positional = [a for a in arguments if not a.startswith("-")]
    refspecs = positional[1:]
    targets = [spec.split(":")[-1].removeprefix("refs/heads/") for spec in refspecs]
    implicit = not refspecs or "HEAD" in targets
    if "main" in targets or (implicit and branch == "main") or "--all" in arguments:
        return "Không push vào main; tạo nhánh và mở PR."
    return None


def check_command(command: str, branch: str) -> str | None:
    for segment in re.split(r"&&|\|\||[;|\n]", command):
        try:
            words = shlex.split(segment)
        except ValueError:
            words = segment.split()
        if words[:1] == ["git"] and "push" in words:
            if reason := check_push(words[words.index("push") + 1 :], branch):
                return reason
        for index, word in enumerate(words):
            writes = word in {">", ">>"} or (index > 0 and words[0] in {"tee", "rm", "mv"})
            target = words[index + 1] if word in {">", ">>"} and index + 1 < len(words) else word
            if writes and (reason := check_path(target)):
                return reason
    return None


def decide(event: dict, branch: str) -> str | None:
    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input", {})
    if tool in EDIT_TOOLS:
        return check_path(tool_input.get("file_path") or tool_input.get("notebook_path") or "")
    if tool in SHELL_TOOLS:
        return check_command(tool_input.get("command", ""), branch)
    return None


def main() -> int:
    event = json.load(sys.stdin)
    reason = decide(event, current_branch(event.get("cwd") or "."))
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
    sys.exit(main())
