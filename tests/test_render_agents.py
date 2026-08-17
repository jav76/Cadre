#!/usr/bin/env python3
"""
test_render_agents.py - Comprehensive Unit Tests for Cadre Generator & Skill Engine.
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# Add scripts directory to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from render_agents import (
    TARGET_REGISTRY,
    AgentContext,
    build_context,
    find_profile_path,
    generate_targets,
    load_json_file,
    main,
    merge_profile_data,
    parse_arguments,
    render_agents_md,
    render_aider_conventions,
    render_antigravity_prompt,
    render_claude_md,
    render_cline_rules,
    render_copilot_instructions,
    render_cursor_mdc,
    render_cursorrules,
    render_windsurf_rules,
    resolve_profiles,
    sanitize_multiline,
    write_rendered_files,
)


class TestAgentContext(unittest.TestCase):
    """Test AgentContext dataclass and factory methods."""

    def test_default_values(self):
        ctx = AgentContext()
        self.assertEqual(ctx.name, "Project")
        self.assertEqual(ctx.stack, "N/A")
        self.assertEqual(ctx.commands, "make test")
        self.assertIn("conventional commit", ctx.git_conventions)

    def test_from_dict_with_known_and_custom_keys(self):
        data = {
            "name": "MyEngine",
            "stack": "Rust / Tokio",
            "commands": "cargo test\ncargo build",
            "custom_sections": {"performance": "Zero-copy I/O only."},
            "extra_note": "Extra unmapped section",
        }
        ctx = AgentContext.from_dict(data)
        self.assertEqual(ctx.name, "MyEngine")
        self.assertEqual(ctx.stack, "Rust / Tokio")
        self.assertIn("performance", ctx.custom_sections)
        self.assertIn("extra_note", ctx.custom_sections)


class TestMultilineSanitization(unittest.TestCase):
    """Test string escaping and multiline cleanup."""

    def test_escaped_newline_replacement(self):
        raw = r"dotnet build\ndotnet test"
        sanitized = sanitize_multiline(raw)
        self.assertEqual(sanitized, "dotnet build\ndotnet test")

    def test_empty_string(self):
        self.assertEqual(sanitize_multiline(""), "")
        self.assertEqual(sanitize_multiline(None), "")


class TestRenderers(unittest.TestCase):
    """Test individual target file formatters."""

    def setUp(self):
        self.ctx = AgentContext(
            name="TestApp",
            stack="Python 3.12 / FastAPI",
            commands="pytest -v\nflake8",
            style="PEP 8, type hints",
            restricted="secrets/, .env",
            rules="Strict async/await only.",
            architecture="src/\n├── api/\n└── core/",
            git_conventions="Conventional commits",
            custom_sections={"database": "PostgreSQL with asyncpg"},
        )

    def test_render_antigravity_prompt(self):
        output = render_antigravity_prompt(self.ctx)
        self.assertIn("<system_context>", output)
        self.assertIn("</system_context>", output)
        self.assertIn("`TestApp`", output)
        self.assertIn("[CORE TECH STACK]", output)
        self.assertIn("Python 3.12 / FastAPI", output)
        self.assertIn("[REPOSITORY ARCHITECTURE & DIRECTORY MAP]", output)
        self.assertIn("[DATABASE]", output)
        self.assertIn("PostgreSQL with asyncpg", output)

    def test_render_agents_md(self):
        output = render_agents_md(self.ctx)
        self.assertIn("# Agent Guidelines & Repository Context: TestApp", output)
        self.assertIn("## 1. Environment & Tech Stack", output)
        self.assertIn("## 2. Build & Verification Commands", output)
        self.assertIn("pytest -v", output)
        self.assertIn("## 5. Architecture & Project Layout", output)
        self.assertIn("## Database", output)

    def test_render_claude_md(self):
        output = render_claude_md(self.ctx)
        self.assertIn("# Claude Code Instructions: TestApp", output)
        self.assertIn("## Essential Commands", output)
        self.assertIn("pytest -v", output)
        self.assertIn("### Project Layout", output)

    def test_render_copilot_instructions(self):
        output = render_copilot_instructions(self.ctx)
        self.assertIn("# GitHub Copilot Instructions for TestApp", output)
        self.assertIn("## Repository Overview", output)
        self.assertIn("secrets/, .env", output)

    def test_render_cursor_mdc(self):
        output = render_cursor_mdc(self.ctx)
        self.assertTrue(output.startswith("---\n"))
        self.assertIn("globs: *", output)
        self.assertIn("alwaysApply: true", output)
        self.assertIn("# Project Context: TestApp", output)

    def test_render_cursorrules(self):
        output = render_cursorrules(self.ctx)
        self.assertIn("# Cursor Rules: TestApp", output)
        self.assertIn("Strict async/await only.", output)

    def test_render_windsurf_rules(self):
        output = render_windsurf_rules(self.ctx)
        self.assertIn("# Windsurf Rules: TestApp", output)
        self.assertIn("Python 3.12 / FastAPI", output)

    def test_render_cline_rules(self):
        output = render_cline_rules(self.ctx)
        self.assertIn("# Cline Operational Guidelines: TestApp", output)
        self.assertIn("Always verify modifications with:", output)

    def test_render_aider_conventions(self):
        output = render_aider_conventions(self.ctx)
        self.assertIn("# Coding Conventions & Project Rules: TestApp", output)
        self.assertIn("pytest -v", output)


class TestTargetGenerationAndFiltering(unittest.TestCase):
    """Test generating full target list and selective targets."""

    def setUp(self):
        self.ctx = AgentContext(name="FilterTest")

    def test_generate_all_targets(self):
        targets = generate_targets(self.ctx, ["all"])
        self.assertEqual(set(targets.keys()), set(TARGET_REGISTRY.keys()))

    def test_generate_specific_targets(self):
        targets = generate_targets(self.ctx, ["antigravity", "claude"])
        self.assertEqual(set(targets.keys()), {"antigravity", "claude"})
        self.assertEqual(targets["antigravity"][0], "ANTIGRAVITY_PROMPT.md")
        self.assertEqual(targets["claude"][0], "CLAUDE.md")

    def test_generate_invalid_target_raises_error(self):
        with self.assertRaises(ValueError):
            generate_targets(self.ctx, ["non_existent_target"])


class TestFileWritingAndDryRun(unittest.TestCase):
    """Test writing rendered files to disk and dry-run behavior."""

    def setUp(self):
        self.ctx = AgentContext(name="DiskTest")
        self.rendered = generate_targets(self.ctx, ["antigravity", "cursor_mdc"])

    def test_write_rendered_files_creates_directories_and_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            out_path = Path(temp_dir)
            written = write_rendered_files(self.rendered, out_path, dry_run=False)

            self.assertEqual(len(written), 2)
            prompt_file = out_path / "ANTIGRAVITY_PROMPT.md"
            mdc_file = out_path / ".cursor" / "rules" / "project-instructions.mdc"

            self.assertTrue(prompt_file.is_file())
            self.assertTrue(mdc_file.is_file())
            self.assertIn("<system_context>", prompt_file.read_text(encoding="utf-8"))
            self.assertIn("alwaysApply: true", mdc_file.read_text(encoding="utf-8"))

    def test_dry_run_does_not_write_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            out_path = Path(temp_dir)
            written = write_rendered_files(self.rendered, out_path, dry_run=True)

            self.assertEqual(len(written), 0)
            self.assertFalse((out_path / "ANTIGRAVITY_PROMPT.md").exists())


class TestProfileResolutionAndComposition(unittest.TestCase):
    """Test discovering, loading, and composing preference profiles."""

    def test_find_bundled_profile_path(self):
        path = find_profile_path("clean-code")
        self.assertIsNotNone(path)
        self.assertTrue(path.is_file())
        self.assertTrue(path.name.endswith("clean-code.json"))

    def test_merge_profile_data(self):
        base = {
            "style": "Base style",
            "rules": "Base rules",
            "restricted": "dir1/, dir2/",
            "custom_sections": {"sec1": "Val1"},
        }
        override = {
            "style": "Extra style",
            "restricted": "dir2/, dir3/",
            "custom_sections": {"sec2": "Val2"},
        }
        merged = merge_profile_data(base, override)
        self.assertIn("Base style", merged["style"])
        self.assertIn("Extra style", merged["style"])
        self.assertEqual(merged["restricted"], "dir1/, dir2/, dir3/")
        self.assertIn("sec1", merged["custom_sections"])
        self.assertIn("sec2", merged["custom_sections"])

    def test_resolve_multiple_bundled_profiles(self):
        composed = resolve_profiles(["clean-code", "python-strict", "security-hardened"])
        self.assertIn("SOLID", composed["style"])
        self.assertIn("PEP 8", composed["style"])
        self.assertIn("defense-in-depth", composed["rules"])
        self.assertIn("python_guidelines", composed["custom_sections"])
        self.assertIn("security_and_compliance", composed["custom_sections"])

    def test_resolve_limine_inspired_profiles(self):
        composed = resolve_profiles(["c-systems", "ai-governance", "strict-git"])
        self.assertIn("C11", composed["stack"])
        self.assertIn("struct foo *ptr", composed["style"])
        self.assertIn("Assisted-by:", composed["git_conventions"])
        self.assertIn("<area>: <Imperative summary>", composed["git_conventions"])
        self.assertIn("human contributor must be in the loop", composed["rules"])
        self.assertIn("c_systems_standards", composed["custom_sections"])
        self.assertIn("ai_compliance_and_responsibility", composed["custom_sections"])
        self.assertIn("commit_message_discipline", composed["custom_sections"])

    def test_resolve_missing_profile_raises_error(self):
        with self.assertRaises(FileNotFoundError):
            resolve_profiles(["non_existent_profile_xyz_123"])


class TestConfigPrecedenceAndCLI(unittest.TestCase):
    """Test configuration hierarchy: CLI > ENV > Config File > Profiles > Defaults."""

    def test_config_file_loading(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as tf:
            json.dump({"name": "ConfigFileProject", "stack": "Go 1.22"}, tf)
            temp_config_path = Path(tf.name)

        try:
            config = load_json_file(temp_config_path)
            self.assertEqual(config["name"], "ConfigFileProject")
            self.assertEqual(config["stack"], "Go 1.22")
        finally:
            temp_config_path.unlink()

    def test_profile_and_config_merging(self):
        profile_data = {
            "style": "Profile style",
            "stack": "Profile stack",
            "rules": "Profile rules",
        }
        file_config = {
            "name": "MyProject",
            "rules": "Repo custom rules",
        }
        args = parse_arguments([])
        ctx = build_context(args, file_config, profile_data)

        self.assertEqual(ctx.name, "MyProject")
        self.assertEqual(ctx.stack, "Profile stack")
        self.assertIn("Profile rules", ctx.rules)
        self.assertIn("Repo custom rules", ctx.rules)

    def test_env_var_overrides_config_and_profiles(self):
        profile_data = {"name": "ProfileProject", "stack": "ProfileStack"}
        file_config = {"name": "ConfigFileProject"}
        args = parse_arguments([])

        with patch.dict(os.environ, {"INPUT_NAME": "EnvProject"}):
            ctx = build_context(args, file_config, profile_data)
            self.assertEqual(ctx.name, "EnvProject")
            self.assertEqual(ctx.stack, "ProfileStack")

    def test_cli_flag_overrides_all(self):
        profile_data = {"name": "ProfileProject", "stack": "ProfileStack"}
        file_config = {"name": "ConfigFileProject"}
        args = parse_arguments(["--name", "CliProject", "--stack", "TypeScript / Node"])

        with patch.dict(os.environ, {"INPUT_NAME": "EnvProject", "INPUT_STACK": "EnvStack"}):
            ctx = build_context(args, file_config, profile_data)
            self.assertEqual(ctx.name, "CliProject")
            self.assertEqual(ctx.stack, "TypeScript / Node")

    def test_main_cli_execution_with_profiles_e2e(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            ret = main(
                [
                    "--profiles",
                    "clean-code,python-strict",
                    "--name",
                    "E2EProject",
                    "--output-dir",
                    temp_dir,
                    "--targets",
                    "agents,claude",
                ]
            )
            self.assertEqual(ret, 0)
            agents_path = Path(temp_dir) / "AGENTS.md"
            claude_path = Path(temp_dir) / "CLAUDE.md"
            self.assertTrue(agents_path.is_file())
            self.assertTrue(claude_path.is_file())
            self.assertIn("SOLID", agents_path.read_text(encoding="utf-8"))
            self.assertIn("PEP 8", claude_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
