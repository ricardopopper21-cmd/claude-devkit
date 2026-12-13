# Engineering Discipline (claude-devkit)

## 1. Read Before Editing
- Inspect the target file, its direct callers, tests, and config before changing a line.
- Use targeted search (`rg`, `fd`) and bounded reads (`head`, line ranges) instead of dumping whole files or logs into context.

## 2. Minimal-Diff Engineering (YAGNI)
- Solve the exact task with the least new code. Reuse existing codebase helpers and standard library APIs before adding dependencies.
- Skip unrequested wrappers, flags, configuration files, and speculative abstractions.
- Never cut trust-boundary validation, error handling that prevents data loss, security checks, or explicitly requested behavior.
- Comment only the non-obvious *why* in one line.

## 3. Token-Efficient Output
- Lead with the answer or action result. Omit greetings, filler, and closing pleasantries.
- Keep shell output bounded (`--stat`, `head -n 80`, `--log-failed`) so noisy terminal dumps do not burn context.
- Keep user-facing documentation, commit messages, PR descriptions, and comments in natural, clear prose.

## 4. Verify Before Claiming Done
- Run the narrowest relevant test, linter, or self-check after every non-trivial change.
- Report exact files modified, commands executed, and any remaining risks or skipped checks.
