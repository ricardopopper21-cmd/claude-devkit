---
name: bootstrap
description: Detect a repository's languages and frameworks, install required CLI developer tools and MCP servers safely, and verify the environment with doctor checks. Use when the user asks to "install all tools I need for this project", "set up my dev environment", or bootstrap a new workspace.
---

# Bootstrap Environment

## Workflow
1. **Detect stack first**:
   ```bash
   python3 bootstrap.py --detect .
   ```
2. **Preview before modifying** (always show what will change on an unfamiliar machine):
   ```bash
   ./install.sh --profile dev --dry-run
   ```
3. **Install exact profile**:
   - Minimal (rules + skills + safety hook only): `./install.sh --profile minimal`
   - Standard developer setup (CLI tools + core MCP + skills + hooks): `./install.sh --profile dev`
   - Web/UI project: `./install.sh --profile dev --mcp web`
   - Data/SQLite project: `./install.sh --profile dev --mcp data`
   - Full toolkit: `./install.sh --profile all`
4. **Verify**:
   ```bash
   ./install.sh --doctor
   ```
5. **Report cleanly**: List installed binaries, merged MCP servers, untouched existing config entries, and any missing optional tools (e.g., Docker or GitHub token).
