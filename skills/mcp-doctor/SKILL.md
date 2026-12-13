---
name: mcp-doctor
description: Safely install, merge, and troubleshoot MCP servers for Claude Code, Cursor, and Antigravity without clobbering existing JSON configurations or leaking tokens.
---

# MCP Doctor

## Workflow
1. **List curated presets**:
   ```bash
   python3 bootstrap.py --list-mcp
   ```
2. **Dry-run before writing**:
   ```bash
   python3 bootstrap.py --apply-mcp core --mcp-target claude --dry-run
   ```
3. **Apply safely** (automatically creates a `.bak.<timestamp>` backup and preserves existing server definitions):
   ```bash
   python3 bootstrap.py --apply-mcp core --mcp-target claude
   ```
4. **Verify runtimes & JSON validity**:
   ```bash
   python3 bootstrap.py --doctor
   ```
5. **Secret hygiene**: Never hardcode tokens into `mcp.json` or `~/.claude.json` if the file is committed; keep `${ENV_VAR}` placeholders and export secrets in your shell profile or secret manager.
