#!/usr/bin/env python3
"""Map every PA2 Must FR to backlog issues.

    python scripts/trace.py            # report; exit 1 if a Must FR has no issue
    python scripts/trace.py --write    # also regenerate docs/traceability.md
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKLOG = ROOT / "docs" / "management" / "ke-hoach" / "01-danh-sach-issue.md"
OUTPUT = ROOT / "docs" / "traceability.md"

# PA2 section 5.1: FR-01..FR-54 are Must except FR-44 (Could); FR-55..FR-62 are Could.
MUST_FR = [n for n in range(1, 55) if n != 44]


def fr_numbers(cell: str) -> set[int]:
    """Expand 'FR-01,02,08' and 'FR-33–35,37' into numbers."""
    found: set[int] = set()
    for group in re.findall(r"\bFR-(\d+(?:\s*[,–-]\s*(?:FR-)?\d+)*)", cell):
        for part in group.replace("FR-", "").split(","):
            bounds = [int(n) for n in re.findall(r"\d+", part)]
            found.update(range(bounds[0], bounds[-1] + 1))
    return found


def coverage(markdown: str) -> dict[int, list[str]]:
    covered: dict[int, list[str]] = {n: [] for n in MUST_FR}
    trace_column = None
    for line in markdown.splitlines():
        cells = [cell.strip() for cell in line.split("|")][1:-1]
        if "Truy vết" in cells:
            trace_column = cells.index("Truy vết")
        elif trace_column is not None and cells and cells[0].startswith("CH-"):
            for number in fr_numbers(cells[trace_column]):
                if number in covered:
                    covered[number].append(cells[0])
    return covered


def render(covered: dict[int, list[str]]) -> str:
    missing = [f"FR-{n:02d}" for n, ids in covered.items() if not ids]
    lines = [
        "# Truy vết FR Must → issue",
        "",
        "Sinh bằng `python scripts/trace.py --write` từ cột Truy vết của",
        "`docs/management/ke-hoach/01-danh-sach-issue.md`. Không sửa tay.",
        "PR, TC và trạng thái chưa điền: chưa có mã tính năng, bản PA4 chưa có trong repo.",
        "",
        f"FR Must: {len(covered)} · đã có issue: {len(covered) - len(missing)} · "
        f"chưa có: {', '.join(missing) or 'không'}",
        "",
        "| FR | Issue | PR | TC |",
        "|---|---|---|---|",
    ]
    lines += [f"| FR-{n:02d} | {', '.join(ids) or '**CHƯA CÓ**'} | – | – |" for n, ids in covered.items()]
    return "\n".join(lines) + "\n"


def main() -> int:
    covered = coverage(BACKLOG.read_text(encoding="utf-8"))
    missing = [f"FR-{n:02d}" for n, ids in covered.items() if not ids]
    if "--write" in sys.argv:
        OUTPUT.write_text(render(covered), encoding="utf-8", newline="\n")
    print(f"FR Must: {len(covered)}; chưa có issue: {', '.join(missing) or 'không'}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
