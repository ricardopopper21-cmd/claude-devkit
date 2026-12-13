---
name: pr-review
description: High-signal code and PR review covering correctness, security, concurrency/load behavior, missing tests, and unnecessary complexity. Use when reviewing a diff, branch, or pull request.
---

# PR Review

## Review Checklist
1. **Read connected code, not just the diff**: Inspect callers, schemas, and tests around every changed symbol.
2. **Rank findings by severity**:
   - `[BLOCKER]` Bugs, data corruption, auth/security flaws, broken contracts.
   - `[RISK]` Missing error handling, race conditions, unbounded memory/queries, untested edge cases.
   - `[TRIM]` Dead code, duplicate helpers, unnecessary abstractions, bloat.
3. **Format each finding on 2 lines**:
   - Location + severity + concrete failure mode.
   - Minimal fix.
4. **Skip style nitpicks** already handled by formatters/linters. If no real issues exist, say so explicitly and note any untested paths.
