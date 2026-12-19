import contextlib
import io
import json
import sys
import threading
import unittest
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import release_tick  # noqa: E402

SECRET = "unit-test-secret-value"


class Handler(BaseHTTPRequestHandler):
    seen: list[tuple[str, str, str | None]] = []
    mode = "ok"

    def do_POST(self) -> None:  # noqa: N802
        Handler.seen.append(
            (self.command, self.path, self.headers.get("X-Scheduler-Secret"))
        )
        if Handler.mode == "redirect":
            self.send_response(307)
            self.send_header("Location", "http://127.0.0.1:1/elsewhere")
            self.end_headers()
            return
        fixed = {"ok": (200, {"processed": 3}), "bad": (200, {"x": 1})}
        code, body = fixed.get(Handler.mode) or (int(Handler.mode), {"detail": "no"})
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args: object) -> None:
        return


class ReleaseTickTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()

    def setUp(self) -> None:
        Handler.seen = []
        Handler.mode = "ok"

    def run_tick(self, env: dict[str, str]) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = release_tick.run(env)
        return code, out.getvalue(), err.getvalue()

    def live(self, **extra: str) -> dict[str, str]:
        return {
            "API_BASE_URL": self.base,
            "SCHEDULER_SECRET": SECRET,
            "DRY_RUN": "false",
            **extra,
        }

    def test_url_requires_https_except_localhost(self) -> None:
        self.assertEqual(
            release_tick.release_url("https://api.example.org/"),
            "https://api.example.org/api/internal/registrations/release",
        )
        for bad in (
            "http://api.example.org",
            "ftp://x",
            "https://u:p@x.org",
            "https://x.org?a=1",
        ):
            with self.assertRaises(ValueError):
                release_tick.release_url(bad)

    def test_dry_run_is_default_and_sends_nothing(self) -> None:
        code, out, _ = self.run_tick(
            {"API_BASE_URL": self.base, "SCHEDULER_SECRET": SECRET}
        )
        self.assertEqual(code, 0)
        self.assertEqual(Handler.seen, [])
        self.assertIn("SCHEDULER_SECRET: configured", out)
        self.assertNotIn(SECRET, out)

    def test_dry_run_reports_missing_without_failing(self) -> None:
        code, out, _ = self.run_tick({"DRY_RUN": "true"})
        self.assertEqual(code, 0)
        self.assertIn("API_BASE_URL: missing", out)
        self.assertIn("SCHEDULER_SECRET: missing", out)

    def test_real_run_without_configuration_fails_without_calling(self) -> None:
        code, _, err = self.run_tick({"DRY_RUN": "false", "API_BASE_URL": self.base})
        self.assertEqual(code, 2)
        self.assertIn("SCHEDULER_SECRET", err)
        self.assertEqual(Handler.seen, [])

    def test_success_posts_secret_header_and_logs_the_call(self) -> None:
        with TemporaryDirectory() as folder:
            summary = Path(folder) / "summary.md"
            code, out, err = self.run_tick(self.live(GITHUB_STEP_SUMMARY=str(summary)))
            row = summary.read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertEqual(
            Handler.seen, [("POST", "/api/internal/registrations/release", SECRET)]
        )
        record = json.loads(out)
        self.assertEqual((record["http_status"], record["processed"]), (200, 3))
        self.assertTrue(row.startswith("| 20") and row.rstrip().endswith("| 200 | 3 |"))
        self.assertNotIn(SECRET, out + err + row)

    def test_non_success_statuses_fail_and_never_echo_the_secret(self) -> None:
        for mode, expected in (("403", 403), ("503", 503), ("500", 500)):
            Handler.mode = mode
            code, out, err = self.run_tick(self.live())
            self.assertEqual(code, 1, mode)
            self.assertEqual(json.loads(out)["http_status"], expected)
            self.assertIsNone(json.loads(out)["processed"])
            self.assertNotIn(SECRET, out + err)

    def test_unexpected_body_fails(self) -> None:
        Handler.mode = "bad"
        code, out, _ = self.run_tick(self.live())
        self.assertEqual(code, 1)
        self.assertIsNone(json.loads(out)["processed"])

    def test_redirect_is_not_followed(self) -> None:
        Handler.mode = "redirect"
        code, out, _ = self.run_tick(self.live())
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["http_status"], 307)
        self.assertEqual(len(Handler.seen), 1)

    def test_unreachable_server_fails_cleanly(self) -> None:
        code, out, err = self.run_tick(self.live(API_BASE_URL="http://127.0.0.1:1"))
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["http_status"], 0)
        self.assertNotIn(SECRET, out + err)

    def test_summary_row_format(self) -> None:
        start = datetime(2026, 12, 19, 1, 0, 0, tzinfo=UTC)
        end = datetime(2026, 12, 19, 1, 0, 2, tzinfo=UTC)
        self.assertEqual(
            release_tick.summary_row(start, end, 200, 0),
            "| 2026-12-19T01:00:00Z | 2026-12-19T01:00:02Z | 2.0 | 200 | 0 |\n",
        )


class WorkflowTest(unittest.TestCase):
    path = (
        Path(__file__).resolve().parents[2]
        / ".github"
        / "workflows"
        / "release-tick.yml"
    )

    def test_schedule_is_disabled_and_secret_is_referenced_not_inlined(self) -> None:
        lines = self.path.read_text(encoding="utf-8").splitlines()
        active = [line for line in lines if not line.lstrip().startswith("#")]
        self.assertFalse(any(line.strip().startswith("schedule:") for line in active))
        self.assertFalse(any("cron:" in line for line in active))
        self.assertIn(
            "SCHEDULER_SECRET: ${{ secrets.SCHEDULER_SECRET }}", "\n".join(active)
        )
        self.assertIn("API_BASE_URL: ${{ vars.API_BASE_URL }}", "\n".join(active))
        self.assertNotIn("set -x", "\n".join(active))


if __name__ == "__main__":
    unittest.main()
