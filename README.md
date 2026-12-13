# claude-devkit

[![CI](https://github.com/ricardopopper21-cmd/claude-devkit/actions/workflows/ci.yml/badge.svg)](https://github.com/ricardopopper21-cmd/claude-devkit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**One-command setup for Claude Code, Codex, Cursor, Gemini CLI, and Antigravity.**

Most "awesome" AI agent repos are giant link directories or 500-skill dumps that bloat your context window and still leave you wiring up CLI tools, MCP JSON files, and safety hooks by hand.

`claude-devkit` gives you a **zero-dependency, idempotent installer** that detects your project stack, installs missing developer CLI tools, merges official MCP servers safely with automatic backups, installs lean token-saving `CLAUDE.md` / `AGENTS.md` rules, adds a Bash safety hook, and drops in **8 high-signal Agent Skills** — without clobbering your existing setup.

---

## Quick Start (1 Command)

```bash
git clone --depth 1 https://github.com/ricardopopper21-cmd/claude-devkit.git
cd claude-devkit
./install.sh --profile dev --dry-run   # preview every change first
./install.sh --profile dev             # install & verify with --doctor
```

### Or Ask Your AI Agent Directly

Paste this into Claude Code, Cursor, Codex, or Antigravity:

> Clone `https://github.com/ricardopopper21-cmd/claude-devkit`, read `llms.txt`, run `python3 bootstrap.py --detect .` on my current repo, and install the recommended profile after showing me `--dry-run`.

---

## Why `claude-devkit` vs Mega-Lists

| Feature | Typical "Awesome" Repo | `claude-devkit` |
|---|---|---|
| One-command setup (`--profile`, `--dry-run`, `--doctor`) | Manual copy-paste | Built-in (`install.sh` + `bootstrap.py`) |
| Safe MCP JSON merging + timestamped `.bak` backups | Overwrites or manual JSON edits | Atomic merge, preserves existing servers |
| Context window footprint | 100-1,000 noisy prompts | 8 sharp `SKILL.md` skills + lean `CLAUDE.md` |
| Automatic repo stack detection (`--detect`) | None | Detects Python, Node/TS, Rust, Go, Docker, SQLite |
| Destructive command & secret-dump safety hook | None | Built-in Claude Code `PreToolUse` guard |
| Machine-readable agent onboarding | None | Native [`llms.txt`](llms.txt) |
| Runtime dependencies | Node/Python/Docker required | Stdlib Python 3.10+ & Bash |

---

## Profiles

| Profile | Command | What It Installs |
|---|---|---|
| `minimal` | `./install.sh --profile minimal` | 8 skills + `CLAUDE.md` rules + Bash safety hook (no OS packages) |
| `dev` *(default)* | `./install.sh --profile dev` | `minimal` + missing CLI tools (`rg`, `jq`, `fd`, `fzf`, `uv`) + `core` MCP |
| `tokens` | `./install.sh --profile tokens` | Token-efficient `CLAUDE.md` + `AGENTS.md` managed rule blocks + safety hook |
| `mcp` | `./install.sh --profile mcp --mcp web` | Safe MCP JSON merge only (`core`, `web`, `data`, `full`, or custom names) |
| `all` | `./install.sh --profile all` | Full CLI tools + `full` MCP suite + skills + `CLAUDE.md` + `AGENTS.md` + hook |

### Multi-Agent Targets

Install skills and MCP configs for your editor or CLI of choice:

```bash
./install.sh --profile minimal --agent claude
./install.sh --profile minimal --agent cursor --project /path/to/repo
./install.sh --profile minimal --agent codex
./install.sh --profile minimal --agent antigravity
```

---

## Curated MCP Presets (`mcp/presets.json`)

| Preset / Server | Purpose | Runtime |
|---|---|---|
| `context7` | Up-to-date library & framework docs | `npx` |
| `filesystem` | Scoped local filesystem operations | `npx` |
| `git` | Local Git inspection and diff tools | `uvx` |
| `github` | Issues, PRs, code search (`GITHUB_PERSONAL_ACCESS_TOKEN`) | `npx` |
| `playwright` | Headless browser automation & UI verification | `npx` |
| `sequential-thinking` | Structured multi-step planning scratchpad | `npx` |
| `fetch` | Clean web/docs fetch to Markdown | `uvx` |
| `sculta` | Code-driven 3D modeling (`.glb`/`.obj`/`.step` + 4-view PNGs) | `npx` |
| `sqlite` | Query and inspect local SQLite databases | `uvx` |

Merge presets cleanly without overwriting your existing servers:

```bash
python3 bootstrap.py --list-mcp
python3 bootstrap.py --apply-mcp core --mcp-target claude --dry-run
python3 bootstrap.py --apply-mcp video --mcp-target claude
```

---

## 9 High-Signal Agent Skills (`skills/`)

Every skill follows the open `SKILL.md` specification and stays short so it does not waste context tokens:

1. [`bootstrap`](skills/bootstrap/SKILL.md) — Auto-detect stack, preview, install tools & MCP, and verify with `--doctor`.
2. [`token-diet`](skills/token-diet/SKILL.md) — Cut input/output token waste 40–70% via targeted search, line slicing, and bounded logs.
3. [`yagni-build`](skills/yagni-build/SKILL.md) — Minimal-diff senior engineering ladder to stop bloat and speculative abstractions.
4. [`pr-review`](skills/pr-review/SKILL.md) — Ranked `[BLOCKER]` / `[RISK]` / `[TRIM]` review grounded in connected callers and tests.
5. [`mcp-doctor`](skills/mcp-doctor/SKILL.md) — Safe MCP installation, backup verification, and secret hygiene.
6. [`repo-map`](skills/repo-map/SKILL.md) — Map any unfamiliar codebase in under 30 seconds.
7. [`debug-root-cause`](skills/debug-root-cause/SKILL.md) — Evidence-first debugging: reproduce, isolate invariant, minimal fix, regression test.
8. [`ship-check`](skills/ship-check/SKILL.md) — Pre-commit/PR gate: diff scope, secret scan, tests, and linters.
9. [`video-code-stack`](skills/video-code-stack/SKILL.md) — Low-token code-first 3D & video pipeline (`Sculta`, Blender skeletal rigging, `HyperFrames`, `Three.js`, `FFmpeg`).

---

## Safety Hook (`hooks/guard-and-trim.sh`)

Installed automatically for Claude Code (`PreToolUse` on `Bash`). Silent (`exit 0`) on normal commands; blocks (`exit 2`) before execution on:
- Recursive force deletes targeting `/`, `/*`, `~`, or `$HOME`
- Force-pushes directly to `main` or `master`
- Destructive `git reset --hard HEAD~...`
- Printing `.env`, `id_rsa`, `id_ed25519`, or `.pem` secret files into agent context

---

## Diagnostics & Stack Detection

```bash
python3 bootstrap.py --detect /path/to/your/repo
./install.sh --doctor
```

## Development & Tests

```bash
python3 -m unittest discover -s tests -v
bash -n install.sh hooks/guard-and-trim.sh
shellcheck install.sh hooks/guard-and-trim.sh
```

## License

[MIT](LICENSE)
