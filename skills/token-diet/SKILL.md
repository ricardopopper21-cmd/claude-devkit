---
name: token-diet
description: Cut prompt, tool-output, and response token waste by 40-70% without losing technical accuracy. Use when working in large repositories, long sessions, or when the user asks to save tokens or be concise.
---

# Token Diet

## Context Savings Rules
1. **Search before reading**: Run `rg -n` or `fd` to pinpoint exact files and line numbers before opening any file.
2. **Slice reads**: Read only the relevant 80-150 line window instead of full 1,000-line files.
3. **Bound command output**:
   - Use `git diff --stat` before reading hunks.
   - Use `git log -n 10 --oneline` instead of unbounded logs.
   - Use `pytest -q --tb=short` or targeted test files instead of full verbose suites during iteration.
   - Pipe long logs through `tail -n 60` or `rg -n "ERROR|FAIL"`.
4. **Dense replies**: Lead with the answer or fix. Omit pleasantries, restatements of the prompt, and redundant summaries after diffs.
5. **Preserve clarity in deliverables**: Keep code comments, commit messages, PR descriptions, and docs in natural prose.
