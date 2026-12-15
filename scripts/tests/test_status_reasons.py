"""Regression checks for GitHub closure reasons (#135)."""

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import status


def issue(number, reason="", dependency="", milestone=""):
    return {
        "number": number,
        "title": f"[CH-{number:03d}] item",
        "state": "CLOSED" if reason else "OPEN",
        "stateReason": reason,
        "body": f"**Phụ thuộc:** {dependency}",
        "milestone": {"title": milestone} if milestone else None,
        "labels": [{"name": "epic:F01"}],
    }


class StatusReasonsTest(unittest.TestCase):
    def test_only_completed_unlocks_direct_dependency(self):
        child = issue(2, dependency="001")
        for reason in ("NOT_PLANNED", "DUPLICATE", "COMPLETED"):
            with self.subTest(reason=reason):
                expected = [child] if reason == "COMPLETED" else []
                self.assertEqual(
                    status.ready_issues([issue(1, reason), child]), expected
                )

    def test_missing_reason_is_not_proof(self):
        parent = issue(1, "COMPLETED")
        del parent["stateReason"]
        self.assertFalse(status.ready_issues([parent, issue(2, dependency="001")]))

    def test_milestone_needs_confirmed_completion(self):
        child = issue(3, dependency="M3 xong")
        first = issue(1, "COMPLETED", milestone="M3 release")
        second = issue(2, "NOT_PLANNED", milestone="M3 release")
        self.assertNotIn(child, status.ready_issues([first, second, child]))
        self.assertNotIn(child, status.ready_issues([child]))
        self.assertIn(child, status.ready_issues([first, child]))

    def test_gh_query_and_progress(self):
        items = [issue(1, "COMPLETED"), issue(2, "NOT_PLANNED"), issue(3)]
        output = io.StringIO()
        with (
            patch.object(status, "gh_json", side_effect=[items, []]) as query,
            redirect_stdout(output),
        ):
            status.main()
        self.assertIn("stateReason", query.call_args_list[0].args[-1].split(","))
        self.assertIn("epic:F01: 1/3 hoàn thành, 1 đóng không làm", output.getvalue())
        self.assertIn("Acceptance Criteria", output.getvalue())
