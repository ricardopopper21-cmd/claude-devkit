---
name: debug-root-cause
description: Evidence-first debugging workflow: reproduce reliably, isolate the exact root cause, apply the smallest fix, and add a regression test.
---

# Debug Root Cause

## Four-Step Loop
1. **Reproduce first**: Run the failing command or write a minimal failing test before proposing any fix.
2. **Trace to the source**: Follow stack traces and inputs to the actual invariant violation. Do not patch downstream symptoms with broad `try/except` blocks or arbitrary retries.
3. **Minimal fix**: Change only what breaks the invariant and check sibling call sites for the same bug class.
4. **Lock it in**: Keep the failing test as a permanent regression test and re-run the suite to confirm green.
