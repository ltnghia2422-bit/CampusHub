# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

@AGENTS.md

## Riêng cho Claude Code
- Lệnh tắt: `/start-issue <số>`, `/finish-issue <số>`, `/pa-check <mã>`, `/handoff <số>`.
- Hook trong `.claude/settings.json`: chặn sửa PDF/DOCX trong `docs/`, ghi `.env`, force-push và push vào `main`. Bị chặn thì đổi cách làm, không lách hook.
- Không đọc `.env`; xem `.env.example`.
