import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".claude" / "hooks"))

import guard  # noqa: E402


def edit(path: str) -> dict:
    return {"tool_name": "Edit", "tool_input": {"file_path": path}}


def shell(command: str) -> dict:
    return {"tool_name": "Bash", "tool_input": {"command": command}}


class GuardTest(unittest.TestCase):
    def test_blocked(self) -> None:
        events = [
            edit(r"D:\repo\docs\PA2-SoftwareRequirementsSpecification.pdf"),
            edit("/repo/docs/pa/PA1.docx"),
            edit("/repo/.env"),
            edit("/repo/back-end/.env.local"),
            shell("git push --force origin feat/x"),
            shell("git push -uf origin feat/x"),
            shell("git push origin +feat/x"),
            shell("git push origin main"),
            shell("cd . && git push origin HEAD:refs/heads/main"),
            shell("echo SECRET=1 > .env"),
            shell("rm docs/PA3-SoftwareDesign.docx.pdf"),
        ]
        for event in events:
            with self.subTest(event=event):
                self.assertIsNotNone(guard.decide(event, "feat/x"))

    def test_push_without_refspec_on_main_is_blocked(self) -> None:
        for command in ("git push", "git push origin", "git push origin HEAD"):
            self.assertIsNotNone(guard.decide(shell(command), "main"))

    def test_allowed(self) -> None:
        events = [
            edit("/repo/.env.example"),
            edit("/repo/docs/STATUS.md"),
            shell("git push -u origin chore/phase0"),
            shell("git push"),
            shell("git commit -m 'docs: explain push to main'"),
            shell("pdftotext docs/PA2-SoftwareRequirementsSpecification.pdf -"),
            shell("cp .env.example /tmp/example"),
        ]
        for event in events:
            with self.subTest(event=event):
                self.assertIsNone(guard.decide(event, "feat/x"))


if __name__ == "__main__":
    unittest.main()
