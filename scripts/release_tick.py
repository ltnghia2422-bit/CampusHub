#!/usr/bin/env python3
"""Call the priority-release endpoint once and record the call (CH-604, ADR-005).

Configuration comes only from the environment, never from arguments:
  API_BASE_URL       base URL of the deployed API (a repository variable, not a secret)
  SCHEDULER_SECRET   value for the X-Scheduler-Secret header (a GitHub Actions secret)
  DRY_RUN            "true" (default) validates the configuration and sends nothing

The secret is never printed, not even inside error messages.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

RELEASE_PATH = "/api/internal/registrations/release"
TIMEOUT_SECONDS = 90  # Render free tier may need a cold start of about a minute.


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse redirects so the secret header is never forwarded to another host."""

    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


def release_url(base_url: str) -> str:
    parsed = urllib.parse.urlsplit(base_url.strip())
    local = parsed.hostname in ("localhost", "127.0.0.1")
    if parsed.scheme != "https" and not (parsed.scheme == "http" and local):
        raise ValueError("API_BASE_URL must be an https URL")
    if not parsed.hostname or parsed.query or parsed.fragment or parsed.username:
        raise ValueError("API_BASE_URL must be a plain base URL")
    return base_url.strip().rstrip("/") + RELEASE_PATH


def missing_settings(env: Mapping[str, str]) -> list[str]:
    return [
        name
        for name in ("API_BASE_URL", "SCHEDULER_SECRET")
        if not env.get(name, "").strip()
    ]


def call_release(url: str, secret: str) -> tuple[int, int | None]:
    """POST once. Returns (http_status, processed); processed is None unless a valid 200."""
    request = urllib.request.Request(
        url, data=b"", method="POST", headers={"X-Scheduler-Secret": secret}
    )
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
            payload = json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        return error.code, None
    processed = payload.get("processed") if isinstance(payload, dict) else None
    if status == 200 and isinstance(processed, int) and not isinstance(processed, bool):
        return status, processed
    return status, None


def summary_row(
    started: datetime, ended: datetime, status: int, processed: int | None
) -> str:
    seconds = (ended - started).total_seconds()
    return (
        f"| {started:%Y-%m-%dT%H:%M:%SZ} | {ended:%Y-%m-%dT%H:%M:%SZ} | {seconds:.1f} "
        f"| {status} | {'' if processed is None else processed} |\n"
    )


def run(env: Mapping[str, str]) -> int:
    missing = missing_settings(env)
    dry_run = env.get("DRY_RUN", "true").strip().lower() != "false"
    if dry_run:
        for name in ("API_BASE_URL", "SCHEDULER_SECRET"):
            print(f"{name}: {'missing' if name in missing else 'configured'}")
        print("dry run: no request sent")
        return 0
    if missing:
        print(f"missing configuration: {', '.join(missing)}", file=sys.stderr)
        return 2
    try:
        url = release_url(env["API_BASE_URL"])
    except ValueError as error:
        print(f"invalid configuration: {error}", file=sys.stderr)
        return 2

    started = datetime.now(UTC)
    began = time.monotonic()
    try:
        status, processed = call_release(url, env["SCHEDULER_SECRET"])
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as error:
        print(f"request failed: {type(error).__name__}", file=sys.stderr)
        status, processed = 0, None
    ended = datetime.now(UTC)
    elapsed = time.monotonic() - began

    print(
        json.dumps(
            {
                "started_at": f"{started:%Y-%m-%dT%H:%M:%SZ}",
                "ended_at": f"{ended:%Y-%m-%dT%H:%M:%SZ}",
                "elapsed_seconds": round(elapsed, 3),
                "http_status": status,
                "processed": processed,
            }
        )
    )
    summary_path = env.get("GITHUB_STEP_SUMMARY", "")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(summary_row(started, ended, status, processed))
    return 0 if processed is not None else 1


if __name__ == "__main__":
    sys.exit(run(os.environ))
