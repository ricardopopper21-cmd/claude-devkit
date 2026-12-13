---
name: repo-map
description: Map any unfamiliar repository's entry points, modules, tests, and build commands in under 30 seconds without burning context on raw file dumps.
---

# Repo Map

## Fast Orientation Sequence
1. **Top-level layout & manifests**:
   ```bash
   fd -d 2 .
   ```
2. **Detect stack and tooling**:
   ```bash
   python3 bootstrap.py --detect .
   ```
3. **Find entry points & tests**:
   - Check `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, or `Makefile` for `scripts` / `test` / `build`.
   - Use `rg -n "def main|func main|export default|app\.listen"` to locate execution entry points.
4. **Summarize in 10 lines max**: Entry points, core modules, test command, build command, and config files before starting implementation.
