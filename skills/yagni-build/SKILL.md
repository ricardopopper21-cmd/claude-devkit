---
name: yagni-build
description: Build features and fixes with the smallest clean diff that fully solves the problem. Use on coding, refactoring, and dependency selection tasks to prevent over-engineering and bloat.
---

# YAGNI Build

## Decision Ladder (Pick the First Option That Works)
1. **Does it need to exist?** Skip unrequested options, extension points, and future-proofing.
2. **Already in the repo?** Reuse the existing pattern or helper.
3. **Standard library?** Prefer built-in modules over new packages.
4. **Existing dependency?** Use what is already in the lockfile before adding a new library.
5. **Direct implementation**: Write the shortest clear code that handles real edge cases.

## Never Compromise On
- Input validation at trust boundaries (user input, network, files, shell args).
- Atomic writes or backups where partial failure causes data loss.
- Security boundaries and secret hygiene.
- At least one focused test for every non-trivial behavior change.
