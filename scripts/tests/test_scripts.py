import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_pr  # noqa: E402
import status  # noqa: E402
import trace as fr_trace  # noqa: E402

GOOD_BODY = """## Issue
Closes #1

## Truy vết
- FR/UC: FR-01

## Bằng chứng
| AC | Bằng chứng | Kết quả |
|---|---|---|
| a | pytest | pass |
"""


class CheckPrTest(unittest.TestCase):
    def test_complete_description_passes(self) -> None:
        changed = ["back-end/app/main.py", check_pr.AI_LOG]
        self.assertEqual(check_pr.problems(GOOD_BODY, changed), [])

    def test_untouched_template_fails_on_every_rule(self) -> None:
        template = Path(__file__).parents[2] / ".github" / "pull_request_template.md"
        body = template.read_text(encoding="utf-8")
        self.assertEqual(len(check_pr.problems(body, ["back-end/app/main.py"])), 4)

    def test_documentation_only_change_needs_no_ai_log(self) -> None:
        self.assertEqual(check_pr.problems(GOOD_BODY, ["docs/STATUS.md"]), [])


class StatusTest(unittest.TestCase):
    def test_dependency_formats(self) -> None:
        self.assertEqual(status.dependency_ids("001,007a"), (["CH-001", "CH-007a"], []))
        self.assertEqual(
            status.dependency_ids("P0-02..04,CH-004"), (["P0-02", "P0-03", "P0-04", "CH-004"], [])
        )
        self.assertEqual(status.dependency_ids("M3 xong"), ([], ["M3"]))
        self.assertEqual(status.dependency_ids("–"), ([], []))


class TraceTest(unittest.TestCase):
    def test_nfr_is_not_an_fr(self) -> None:
        self.assertEqual(fr_trace.fr_numbers("NFR-02"), set())
        self.assertEqual(fr_trace.fr_numbers("FR-02"), {2})
        self.assertEqual(fr_trace.fr_numbers("FR-24,25,27,28; NFR-02"), {24, 25, 27, 28})
        self.assertEqual(fr_trace.fr_numbers("NFR-05–07; FR-38; NFR-12,13"), {38})

    def test_lists_and_ranges(self) -> None:
        self.assertEqual(fr_trace.fr_numbers("UC-01; FR-01,02,08"), {1, 2, 8})
        self.assertEqual(fr_trace.fr_numbers("FR-33–35,37"), {33, 34, 35, 37})
        self.assertEqual(fr_trace.fr_numbers("PA3 CMP-07, BR-13"), set())


if __name__ == "__main__":
    unittest.main()
