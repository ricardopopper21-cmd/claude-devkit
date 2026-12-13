#!/usr/bin/env python3
"""Zero-dependency bootstrapper for claude-devkit.

Handles stack detection, safe JSON MCP config merging, skill & rule installation,
Claude Code safety hooks, and environment health checks (--doctor).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
PRESETS_FILE = ROOT / "mcp" / "presets.json"
SKILLS_DIR = ROOT / "skills"
RULES_DIR = ROOT / "rules"
HOOKS_DIR = ROOT / "hooks"

MANAGED_START = "<!-- claude-devkit:start -->"
MANAGED_END = "<!-- claude-devkit:end -->"

DOCTOR_BINS = [
    ("git", "core", "Version control"),
    ("gh", "core", "GitHub CLI"),
    ("rg", "core", "ripgrep fast code search"),
    ("jq", "core", "JSON processor"),
    ("python3", "core", "Python 3 runtime"),
    ("node", "core", "Node.js runtime"),
    ("npx", "mcp", "Node package runner for MCP servers"),
    ("uv", "fast", "Fast Python package & tool manager"),
    ("uvx", "mcp", "Run Python MCP servers without polluting venvs"),
    ("fd", "fast", "Fast file finder (fdfind on Debian/Ubuntu)"),
    ("fzf", "fast", "Fuzzy finder"),
    ("shellcheck", "lint", "Shell script linter"),
    ("docker", "optional", "Container runtime"),
]

STACK_SIGNATURES: list[tuple[str, list[str], list[str], list[str]]] = [
    (
        "python",
        ["pyproject.toml", "requirements.txt", "setup.py", "Pipfile"],
        ["python3", "uv", "rg", "jq"],
        ["context7", "git", "fetch"],
    ),
    (
        "node-ts",
        ["package.json", "tsconfig.json", "pnpm-lock.yaml", "yarn.lock"],
        ["node", "npx", "rg", "jq"],
        ["context7", "git", "playwright"],
    ),
    (
        "rust",
        ["Cargo.toml"],
        ["cargo", "rustc", "rg"],
        ["context7", "git"],
    ),
    (
        "go",
        ["go.mod"],
        ["go", "rg"],
        ["context7", "git"],
    ),
    (
        "docker",
        ["Dockerfile", "docker-compose.yml", "compose.yaml"],
        ["docker"],
        ["filesystem"],
    ),
    (
        "sqlite",
        ["*.db", "*.sqlite", "*.sqlite3"],
        ["sqlite3"],
        ["sqlite"],
    ),
]


def load_presets() -> dict[str, Any]:
    with PRESETS_FILE.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def atomic_write_text(path: Path, content: str, dry_run: bool = False) -> None:
    if dry_run:
        print(f"[dry-run] write {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = path.with_name(f"{path.name}.bak.{ts}")
        shutil.copy2(path, backup)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp:
            tmp.write(content)
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def load_json_or_empty(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {}
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {path}, got {type(data).__name__}")
    return data


def target_mcp_paths(target: str, home: Path, cwd: Path) -> list[Path]:
    mapping = {
        "claude": [home / ".claude.json"],
        "cursor": [cwd / ".cursor" / "mcp.json"],
        "antigravity": [home / ".gemini" / "antigravity" / "mcp_config.json"],
    }
    if target == "all":
        return [p for paths in mapping.values() for p in paths]
    if target not in mapping:
        raise ValueError(f"Unknown MCP target: {target}")
    return mapping[target]


def resolve_mcp_names(spec: str, presets: dict[str, Any]) -> list[str]:
    profiles = presets["profiles"]
    servers = presets["servers"]
    resolved: list[str] = []
    for item in [s.strip() for s in spec.split(",") if s.strip()]:
        if item in profiles:
            for name in profiles[item]:
                if name not in resolved:
                    resolved.append(name)
        elif item in servers:
            if item not in resolved:
                resolved.append(item)
        else:
            valid = sorted(set(profiles) | set(servers))
            raise ValueError(f"Unknown MCP profile or server '{item}'. Valid: {', '.join(valid)}")
    return resolved


def merge_mcp_config(
    config_path: Path,
    server_names: list[str],
    presets: dict[str, Any],
    overwrite: bool = False,
    dry_run: bool = False,
) -> tuple[list[str], list[str]]:
    data = load_json_or_empty(config_path)
    mcp_servers = data.setdefault("mcpServers", {})
    if not isinstance(mcp_servers, dict):
        raise ValueError(f"'mcpServers' in {config_path} must be a JSON object")

    added: list[str] = []
    skipped: list[str] = []
    for name in server_names:
        if name in mcp_servers and not overwrite:
            skipped.append(name)
            continue
        spec = presets["servers"][name]
        entry: dict[str, Any] = {"command": spec["command"], "args": list(spec["args"])}
        if spec.get("env"):
            entry["env"] = dict(spec["env"])
        mcp_servers[name] = entry
        added.append(name)

    if added:
        atomic_write_text(config_path, json.dumps(data, indent=2) + "\n", dry_run=dry_run)
    return added, skipped


def install_skills(
    target: str,
    home: Path,
    project: Path | None = None,
    dry_run: bool = False,
) -> list[str]:
    dest_map = {
        "claude": (project / ".claude" / "skills") if project else (home / ".claude" / "skills"),
        "codex": (project / ".codex" / "skills") if project else (home / ".codex" / "skills"),
        "cursor": (project / ".cursor" / "skills") if project else (home / ".cursor" / "skills"),
        "antigravity": home / ".gemini" / "antigravity" / "skills",
    }
    if target not in dest_map:
        raise ValueError(f"Unknown skill target: {target}")
    dest_root = dest_map[target]
    installed: list[str] = []

    for skill_md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        skill_name = skill_md.parent.name
        dst = dest_root / skill_name
        if dry_run:
            print(f"[dry-run] install skill {skill_name} -> {dst}")
        else:
            dst.mkdir(parents=True, exist_ok=True)
            shutil.copy2(skill_md, dst / "SKILL.md")
        installed.append(skill_name)
    return installed


def upsert_managed_block(existing: str, block_body: str) -> str:
    wrapped = f"{MANAGED_START}\n{block_body.strip()}\n{MANAGED_END}\n"
    if MANAGED_START in existing and MANAGED_END in existing:
        start_idx = existing.index(MANAGED_START)
        end_idx = existing.index(MANAGED_END) + len(MANAGED_END)
        before = existing[:start_idx].rstrip()
        after = existing[end_idx:].lstrip("\n")
        parts = [p for p in [before, wrapped.strip(), after] if p]
        return "\n\n".join(parts) + "\n"
    if existing.strip():
        return existing.rstrip() + "\n\n" + wrapped
    return wrapped


def install_rules(
    target: str,
    dest_dir: Path,
    dry_run: bool = False,
) -> Path:
    file_map = {
        "claude": (RULES_DIR / "CLAUDE.md", dest_dir / "CLAUDE.md"),
        "agents": (RULES_DIR / "AGENTS.md", dest_dir / "AGENTS.md"),
    }
    if target not in file_map:
        raise ValueError(f"Unknown rules target: {target}")
    src, dst = file_map[target]
    existing = dst.read_text(encoding="utf-8") if dst.exists() else ""
    merged = upsert_managed_block(existing, src.read_text(encoding="utf-8"))
    atomic_write_text(dst, merged, dry_run=dry_run)
    return dst


def install_hooks(home: Path, dry_run: bool = False) -> Path:
    hooks_dest = home / ".claude" / "hooks" / "guard-and-trim.sh"
    settings_path = home / ".claude" / "settings.json"

    if dry_run:
        print(f"[dry-run] copy {HOOKS_DIR / 'guard-and-trim.sh'} -> {hooks_dest}")
    else:
        hooks_dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(HOOKS_DIR / "guard-and-trim.sh", hooks_dest)
        hooks_dest.chmod(0o755)

    settings = load_json_or_empty(settings_path)
    hooks = settings.setdefault("hooks", {})
    pre_tool = hooks.setdefault("PreToolUse", [])
    hook_cmd = str(hooks_dest)

    already = any(
        isinstance(item, dict)
        and any(
            isinstance(h, dict) and h.get("command") == hook_cmd
            for h in item.get("hooks", [])
        )
        for item in pre_tool
    )
    if not already:
        pre_tool.append(
            {
                "matcher": "Bash",
                "hooks": [{"type": "command", "command": hook_cmd}],
            }
        )
        atomic_write_text(settings_path, json.dumps(settings, indent=2) + "\n", dry_run=dry_run)
    return settings_path


def detect_stack(project_dir: Path) -> dict[str, Any]:
    detected: list[str] = []
    tools: list[str] = ["git", "gh", "rg", "jq"]
    mcp: list[str] = ["context7", "git"]

    for name, patterns, req_tools, req_mcp in STACK_SIGNATURES:
        matched = False
        for pat in patterns:
            if "*" in pat:
                if any(project_dir.glob(pat)):
                    matched = True
                    break
            elif (project_dir / pat).exists():
                matched = True
                break
        if matched:
            detected.append(name)
            for t in req_tools:
                if t not in tools:
                    tools.append(t)
            for m in req_mcp:
                if m not in mcp:
                    mcp.append(m)

    missing_tools = [t for t in tools if not shutil.which(t)]
    return {
        "project": str(project_dir),
        "stacks": detected or ["generic"],
        "recommended_tools": tools,
        "missing_tools": missing_tools,
        "recommended_mcp": mcp,
        "recommended_command": (
            f"./install.sh --profile dev --mcp {','.join(mcp)}"
            if detected
            else "./install.sh --profile minimal"
        ),
    }


def run_doctor(home: Path, cwd: Path) -> int:
    print("claude-devkit doctor")
    print("=" * 48)
    core_missing = 0
    for binary, group, desc in DOCTOR_BINS:
        found = shutil.which(binary)
        if not found and binary == "fd":
            found = shutil.which("fdfind")
        status = "OK  " if found else ("MISS" if group == "core" else "OPT ")
        if not found and group == "core":
            core_missing += 1
        loc = found or "not installed"
        print(f"[{status}] {binary:<11} ({group:<8}) {desc} -> {loc}")

    print("-" * 48)
    for label, path in [
        ("Claude MCP", home / ".claude.json"),
        ("Claude Settings", home / ".claude" / "settings.json"),
        ("Cursor MCP", cwd / ".cursor" / "mcp.json"),
    ]:
        if path.exists():
            try:
                data = load_json_or_empty(path)
                count = len(data.get("mcpServers", {})) if "mcp" in label.lower() else len(data.get("hooks", {}))
                print(f"[OK  ] {label:<16} valid JSON ({count} entries) -> {path}")
            except Exception as exc:
                print(f"[ERR ] {label:<16} invalid JSON: {exc} -> {path}")
                core_missing += 1
        else:
            print(f"[INFO] {label:<16} not configured yet -> {path}")

    skills_dir = home / ".claude" / "skills"
    installed_skills = sorted(p.parent.name for p in skills_dir.glob("*/SKILL.md")) if skills_dir.exists() else []
    print(f"[INFO] Installed Claude skills ({len(installed_skills)}): {', '.join(installed_skills) or 'none'}")
    print("=" * 48)
    print("Status: READY" if core_missing == 0 else f"Status: {core_missing} core item(s) missing")
    return 0 if core_missing == 0 else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="bootstrap.py",
        description="Zero-dependency setup manager for Claude Code and AI coding agents.",
    )
    p.add_argument("--home", type=Path, default=Path.home(), help="Override home directory (useful for testing).")
    p.add_argument("--cwd", type=Path, default=Path.cwd(), help="Override working directory.")
    p.add_argument("--dry-run", action="store_true", help="Preview changes without modifying files.")
    p.add_argument("--list-mcp", action="store_true", help="List available MCP profiles and servers.")
    p.add_argument("--list-skills", action="store_true", help="List bundled skills.")
    p.add_argument("--detect", type=Path, metavar="DIR", help="Inspect a repository and recommend tools + MCP.")
    p.add_argument("--apply-mcp", metavar="SPEC", help="Comma-separated MCP profile(s) or server name(s).")
    p.add_argument("--mcp-target", default="claude", choices=["claude", "cursor", "antigravity", "all"])
    p.add_argument("--overwrite", action="store_true", help="Overwrite existing MCP entries with the same name.")
    p.add_argument("--install-skills", choices=["claude", "codex", "cursor", "antigravity"])
    p.add_argument("--project", type=Path, help="Install skills/rules into a project directory instead of $HOME.")
    p.add_argument("--install-rules", choices=["claude", "agents"])
    p.add_argument("--install-hooks", action="store_true", help="Install Claude Code Bash safety hook.")
    p.add_argument("--doctor", action="store_true", help="Check binaries, MCP JSON configs, hooks, and skills.")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    presets = load_presets()
    ran_action = False

    if args.list_mcp:
        ran_action = True
        print("Profiles:")
        for prof, names in presets["profiles"].items():
            print(f"  {prof:<8} -> {', '.join(names)}")
        print("\nServers:")
        for name, spec in presets["servers"].items():
            print(f"  {name:<20} {spec['description']}")

    if args.list_skills:
        ran_action = True
        for skill_md in sorted(SKILLS_DIR.glob("*/SKILL.md")):
            print(f"  {skill_md.parent.name}")

    if args.detect:
        ran_action = True
        print(json.dumps(detect_stack(args.detect.resolve()), indent=2))

    if args.apply_mcp:
        ran_action = True
        names = resolve_mcp_names(args.apply_mcp, presets)
        for cfg_path in target_mcp_paths(args.mcp_target, args.home, args.cwd):
            added, skipped = merge_mcp_config(
                cfg_path, names, presets, overwrite=args.overwrite, dry_run=args.dry_run
            )
            print(f"MCP {cfg_path}: added={added or 'none'}, kept_existing={skipped or 'none'}")

    if args.install_skills:
        ran_action = True
        installed = install_skills(args.install_skills, args.home, args.project, dry_run=args.dry_run)
        print(f"Installed {len(installed)} skills for {args.install_skills}: {', '.join(installed)}")

    if args.install_rules:
        ran_action = True
        dest_dir = args.project if args.project else (args.home / ".claude" if args.install_rules == "claude" else args.cwd)
        dst = install_rules(args.install_rules, dest_dir, dry_run=args.dry_run)
        print(f"Updated rules: {dst}")

    if args.install_hooks:
        ran_action = True
        dst = install_hooks(args.home, dry_run=args.dry_run)
        print(f"Configured Claude safety hook in: {dst}")

    if args.doctor:
        ran_action = True
        return run_doctor(args.home, args.cwd)

    if not ran_action:
        build_parser().print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
