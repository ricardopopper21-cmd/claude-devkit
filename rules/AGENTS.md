# Agent Rules (claude-devkit)

Applies across Claude Code, Codex, Cursor, Gemini CLI, and Antigravity.

- **Scope first**: Read touched files, callers, and tests before editing. Do not add unrequested features, abstractions, or dependencies.
- **Bounded context**: Prefer `rg`, `fd`, `git diff --stat`, and targeted line slices over dumping large files or verbose logs.
- **Safe edits**: Never print secret files (`.env`, private keys) into context. Never force-push to default branches or run destructive resets without explicit confirmation.
- **Proof of work**: Run relevant tests/linters before reporting completion and cite exact results.
- **Concise replies**: Answer first, skip filler, preserve every exact path, symbol, command, and number.
