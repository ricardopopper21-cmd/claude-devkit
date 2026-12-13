---
name: ship-check
description: Pre-commit and pre-PR verification gate: tests, linters, secret scan, clean diff inspection, and concise commit/PR summary.
---

# Ship Check

## Pre-Flight Gate
1. **Review diff scope**:
   ```bash
   git status -s && git diff --stat
   ```
2. **Scan for accidental secrets or debug artifacts**:
   ```bash
   git diff | rg -n "(AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|BEGIN PRIVATE KEY|console\.log\(|breakpoint\(\))" || true
   ```
3. **Run project checks**: Execute unit tests, type checks, and linters (`pytest`, `npm test`, `shellcheck`, etc.).
4. **Ship clean**: Stage intentional files only, write an intent-focused Conventional Commit message, and verify CI passes.
