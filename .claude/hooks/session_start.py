#!/usr/bin/env python3
"""SessionStart hook: put docs/STATUS.md into the new session's context."""

import os
import sys
from pathlib import Path

root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
status = root / "docs" / "STATUS.md"
if status.exists():
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(status.read_text(encoding="utf-8").splitlines()[:40]))
