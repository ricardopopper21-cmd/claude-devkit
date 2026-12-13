"""Automated tests for claude-devkit bootstrapper, presets, skills, and safety hook."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import bootstrap

ROOT = Path(__file__).resolve().parent.parent


class TestBootstrap(unittest.TestCase):
    def test_presets_schema_valid(self) -> None:
        presets = bootstrap.load_presets()
        self.assertIn("profiles", presets)
        self.assertIn("servers", presets)
        for profile_name, server_list in presets["profiles"].items():
            self.assertTrue(server_list, f"Profile {profile_name} is empty")
            for server in server_list:
                self.assertIn(server, presets["servers"])
                spec = presets["servers"][server]
                self.assertIn("command", spec)
                self.assertIsInstance(spec["args"], list)

    def test_mcp_merge_preserves_existing_and_creates_backup(self) -> None:
        presets = bootstrap.load_presets()
        with tempfile.TemporaryDirectory() as td:
            cfg = Path(td) / ".claude.json"
            original = {"mcpServers": {"custom": {"command": "echo", "args": ["hi"]}}, "theme": "dark"}
            cfg.write_text(json.dumps(original), encoding="utf-8")

            added, skipped = bootstrap.merge_mcp_config(cfg, ["context7", "git"], presets)
            self.assertEqual(added, ["context7", "git"])
            self.assertEqual(skipped, [])

            merged = json.loads(cfg.read_text(encoding="utf-8"))
            self.assertEqual(merged["theme"], "dark")
            self.assertIn("custom", merged["mcpServers"])
            self.assertIn("context7", merged["mcpServers"])
            self.assertIn("git", merged["mcpServers"])

            backups = list(Path(td).glob(".claude.json.bak.*"))
            self.assertEqual(len(backups), 1)

            # Re-applying without --overwrite skips existing servers cleanly
            added2, skipped2 = bootstrap.merge_mcp_config(cfg, ["context7", "git"], presets)
            self.assertEqual(added2, [])
            self.assertEqual(skipped2, ["context7", "git"])

    def test_managed_rules_block_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td)
            claude_md = dest / "CLAUDE.md"
            claude_md.write_text("# My Personal Rules\nKeep tests fast.\n", encoding="utf-8")

            bootstrap.install_rules("claude", dest)
            first = claude_md.read_text(encoding="utf-8")
            self.assertIn("# My Personal Rules", first)
            self.assertIn(bootstrap.MANAGED_START, first)
            self.assertIn(bootstrap.MANAGED_END, first)

            bootstrap.install_rules("claude", dest)
            second = claude_md.read_text(encoding="utf-8")
            self.assertEqual(first, second)
            self.assertEqual(second.count(bootstrap.MANAGED_START), 1)

    def test_install_skills_and_hooks_isolated(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            installed = bootstrap.install_skills("claude", home)
            self.assertGreaterEqual(len(installed), 8)
            for name in installed:
                skill_file = home / ".claude" / "skills" / name / "SKILL.md"
                text = skill_file.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"), f"{name} missing YAML frontmatter")
                self.assertIn(f"name: {name}", text)

            settings_path = bootstrap.install_hooks(home)
            settings = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(len(settings["hooks"]["PreToolUse"]), 1)

            # Idempotent re-run must not duplicate hook entry
            bootstrap.install_hooks(home)
            settings2 = json.loads(settings_path.read_text(encoding="utf-8"))
            self.assertEqual(len(settings2["hooks"]["PreToolUse"]), 1)

    def test_detect_stack(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td)
            (proj / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (proj / "package.json").write_text("{}\n", encoding="utf-8")
            info = bootstrap.detect_stack(proj)
            self.assertIn("python", info["stacks"])
            self.assertIn("node-ts", info["stacks"])
            self.assertIn("playwright", info["recommended_mcp"])

    def test_safety_hook_blocks_dangerous_and_allows_safe(self) -> None:
        hook = ROOT / "hooks" / "guard-and-trim.sh"
        safe = subprocess.run(
            ["bash", str(hook)],
            input=json.dumps({"tool_input": {"command": "git status -s"}}),
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(safe.returncode, 0)

        for bad_cmd in [
            "rm -rf /",
            "git push --force origin main",
            "cat .env",
            "git reset --hard HEAD~3",
        ]:
            res = subprocess.run(
                ["bash", str(hook)],
                input=json.dumps({"tool_input": {"command": bad_cmd}}),
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(res.returncode, 2, f"Expected hook to block: {bad_cmd}")


if __name__ == "__main__":
    unittest.main()
