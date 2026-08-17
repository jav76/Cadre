#!/usr/bin/env python3
"""
render_agents.py - Cadre (Agent Context & Preference Scaffold Generator).

Generates consistent, specialized context guidance files across various AI agent platforms
(Antigravity, OpenAI/Standard AGENTS.md, Claude Code CLI, GitHub Copilot, Cursor IDE,
Windsurf, Cline, and Aider) by composing modular user/team preference profiles and repository configs.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import os
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple


@dataclasses.dataclass
class AgentContext:
    """Represents the structured context and guidelines for a project repository."""

    name: str = "Project"
    stack: str = "N/A"
    commands: str = "make test"
    style: str = "Follow standard idiomatic conventions."
    restricted: str = "None"
    rules: str = ""
    architecture: str = ""
    git_conventions: str = "Follow conventional commit format (feat:, fix:, refactor:, test:, chore:)."
    custom_sections: Dict[str, str] = dataclasses.field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> AgentContext:
        """Create an AgentContext instance from a raw dictionary."""
        known_keys = {
            "name",
            "stack",
            "commands",
            "style",
            "restricted",
            "rules",
            "architecture",
            "git_conventions",
            "extends",
            "profiles",
        }
        custom = {k: str(v) for k, v in data.items() if k not in known_keys and k != "custom_sections"}
        if "custom_sections" in data and isinstance(data["custom_sections"], dict):
            custom.update({k: str(v) for k, v in data["custom_sections"].items()})

        return cls(
            name=str(data.get("name", "Project")),
            stack=str(data.get("stack", "N/A")),
            commands=str(data.get("commands", "make test")),
            style=str(data.get("style", "Follow standard idiomatic conventions.")),
            restricted=str(data.get("restricted", "None")),
            rules=str(data.get("rules", "")),
            architecture=str(data.get("architecture", "")),
            git_conventions=str(
                data.get(
                    "git_conventions",
                    "Follow conventional commit format (feat:, fix:, refactor:, test:, chore:).",
                )
            ),
            custom_sections=custom,
        )


def sanitize_multiline(text: str) -> str:
    """Sanitize literal '\\n' sequences and trim excess whitespace."""
    if not text:
        return ""
    return text.replace(r"\n", "\n").strip()


def render_custom_markdown_sections(ctx: AgentContext) -> str:
    """Render custom sections in markdown format."""
    if not ctx.custom_sections:
        return ""
    blocks: List[str] = []
    for title, content in ctx.custom_sections.items():
        cleaned_title = title.replace("_", " ").title()
        blocks.append(f"## {cleaned_title}\n{sanitize_multiline(content)}")
    return "\n\n" + "\n\n".join(blocks)


def render_custom_xml_sections(ctx: AgentContext) -> str:
    """Render custom sections in XML tagged format."""
    if not ctx.custom_sections:
        return ""
    blocks: List[str] = []
    for title, content in ctx.custom_sections.items():
        tag = title.upper().replace(" ", "_").replace("-", "_")
        blocks.append(f"[{tag}]\n{sanitize_multiline(content)}")
    return "\n\n" + "\n\n".join(blocks)


# ---------------------------------------------------------------------------
# Specialized Renderers
# ---------------------------------------------------------------------------


def render_antigravity_prompt(ctx: AgentContext) -> str:
    """Render a self-contained, copy-ready system prompt for Antigravity or Web chat boxes."""
    cleaned_commands = sanitize_multiline(ctx.commands)
    rules_text = sanitize_multiline(ctx.rules) if ctx.rules else "Follow idiomatic repository patterns and best practices."
    arch_block = f"\n\n[REPOSITORY ARCHITECTURE & DIRECTORY MAP]\n{sanitize_multiline(ctx.architecture)}" if ctx.architecture else ""
    git_block = f"\n\n[GIT & CONTRIBUTION WORKFLOW]\n{sanitize_multiline(ctx.git_conventions)}" if ctx.git_conventions else ""
    custom_block = render_custom_xml_sections(ctx)

    return f"""<!--
COPY-PASTE READY: Antigravity System Context & Instruction Block
Paste this entire document into your system prompt or chat session to initialize context.
-->
<system_context>
You are an expert autonomous software engineer working on `{ctx.name}`.

[CORE TECH STACK]
{sanitize_multiline(ctx.stack)}

[OPERATIONAL CONSTRAINTS & DIRECTIVES]
{rules_text}

[BUILD, TEST & VERIFICATION COMMANDS]
Execute these commands before completing any task:
```bash
{cleaned_commands}
```

[CODE STYLE & CONVENTIONS]
{sanitize_multiline(ctx.style)}

[RESTRICTED PATHS & GUARDRAILS]
- Restricted paths / prohibited zones: {sanitize_multiline(ctx.restricted)}
- Never modify lockfiles or auto-generated code directly unless explicitly requested.
- Ensure zero build/compilation errors or warnings before submitting changes.{arch_block}{git_block}{custom_block}

[VERIFICATION CHECKLIST]
1. Verify changes build cleanly without errors or warnings.
2. Run all relevant automated unit/integration tests and verify they pass.
3. Ensure code conforms to specified architectural patterns and formatting guidelines.
</system_context>
""".strip() + "\n"


def render_agents_md(ctx: AgentContext) -> str:
    """Render AGENTS.md following standard open repository conventions."""
    cleaned_commands = sanitize_multiline(ctx.commands)
    rules_text = sanitize_multiline(ctx.rules) if ctx.rules else "Follow standard idiomatic conventions."
    arch_section = f"\n\n## 5. Architecture & Project Layout\n{sanitize_multiline(ctx.architecture)}" if ctx.architecture else ""
    git_section = f"\n\n## 6. Git & Branching Conventions\n{sanitize_multiline(ctx.git_conventions)}" if ctx.git_conventions else ""
    custom_section = render_custom_markdown_sections(ctx)

    return f"""# Agent Guidelines & Repository Context: {ctx.name}

## 1. Environment & Tech Stack
- **Core Stack**: {sanitize_multiline(ctx.stack)}
- **Runtime & Architectural Directives**: {rules_text}

## 2. Build & Verification Commands
Execute these commands to build, test, and verify all proposed modifications:
```bash
{cleaned_commands}
```

## 3. Code Style & Architecture
- **Conventions**: {sanitize_multiline(ctx.style)}

## 4. Guardrails & Prohibited Zones
- **Restricted Directories & Files**: {sanitize_multiline(ctx.restricted)}
- Do not modify vendored libraries or auto-generated artifacts without authorization.
- Preserve backwards compatibility and do not introduce external dependencies without explicit approval.{arch_section}{git_section}{custom_section}

## 7. Verification Checklist
1. Code compiles and lints without warnings.
2. All existing and new automated tests pass.
3. Commits follow defined semantic guidelines.
""".strip() + "\n"


def render_claude_md(ctx: AgentContext) -> str:
    """Render CLAUDE.md optimized for Claude Code CLI token efficiency and tool execution."""
    cleaned_commands = sanitize_multiline(ctx.commands)
    rules_text = sanitize_multiline(ctx.rules) if ctx.rules else "Follow idiomatic repository patterns."
    arch_block = f"\n\n### Project Layout\n{sanitize_multiline(ctx.architecture)}" if ctx.architecture else ""
    git_block = f"\n\n### Git Conventions\n{sanitize_multiline(ctx.git_conventions)}" if ctx.git_conventions else ""
    custom_block = render_custom_markdown_sections(ctx)

    return f"""# Claude Code Instructions: {ctx.name}

## Essential Commands
```bash
{cleaned_commands}
```

## Tech Stack
{sanitize_multiline(ctx.stack)}

## Guidelines & Constraints
- {rules_text}
- **Style**: {sanitize_multiline(ctx.style)}
- **Restricted Areas**: {sanitize_multiline(ctx.restricted)}{arch_block}{git_block}{custom_block}

## Workflow Rules
1. Run tests before completing modifications.
2. Do not modify restricted paths or generate unrequested boilerplate.
3. Keep diffs focused and minimal.
""".strip() + "\n"


def render_copilot_instructions(ctx: AgentContext) -> str:
    """Render .github/copilot-instructions.md for GitHub Copilot Chat and Inline Completion."""
    cleaned_commands = sanitize_multiline(ctx.commands)
    rules_text = sanitize_multiline(ctx.rules) if ctx.rules else "Follow idiomatic conventions."
    arch_block = f"\n\n## Architecture\n{sanitize_multiline(ctx.architecture)}" if ctx.architecture else ""
    custom_block = render_custom_markdown_sections(ctx)

    return f"""# GitHub Copilot Instructions for {ctx.name}

## Repository Overview
- **Primary Stack**: {sanitize_multiline(ctx.stack)}
- **Key Directives**: {rules_text}

## Code Style & Standards
{sanitize_multiline(ctx.style)}

## Build & Test Workflow
Always ensure generated code passes the following checks:
```bash
{cleaned_commands}
```

## Boundaries & Prohibited Zones
- Do not edit: {sanitize_multiline(ctx.restricted)}
- Maintain consistent typing, error handling, and test coverage.{arch_block}{custom_block}
""".strip() + "\n"


def render_cursor_mdc(ctx: AgentContext) -> str:
    """Render .cursor/rules/project-instructions.mdc with modern Cursor MDC frontmatter."""
    cleaned_commands = sanitize_multiline(ctx.commands)
    rules_text = sanitize_multiline(ctx.rules) if ctx.rules else "Follow standard idiomatic conventions."
    arch_block = f"\n\n## Architecture Map\n{sanitize_multiline(ctx.architecture)}" if ctx.architecture else ""
    git_block = f"\n\n## Git Workflow\n{sanitize_multiline(ctx.git_conventions)}" if ctx.git_conventions else ""
    custom_block = render_custom_markdown_sections(ctx)

    return f"""---
description: Core project rules, verification commands, and style conventions for {ctx.name}
globs: *
alwaysApply: true
---

# Project Context: {ctx.name}

## Tech Stack
{sanitize_multiline(ctx.stack)}

## Operational Rules
{rules_text}

## Build & Verification
```bash
{cleaned_commands}
```

## Code Style Guidelines
{sanitize_multiline(ctx.style)}

## Prohibited Zones & Guardrails
- {sanitize_multiline(ctx.restricted)}{arch_block}{git_block}{custom_block}
""".strip() + "\n"


def render_cursorrules(ctx: AgentContext) -> str:
    """Render legacy .cursorrules file for older Cursor setups."""
    cleaned_commands = sanitize_multiline(ctx.commands)
    rules_text = sanitize_multiline(ctx.rules) if ctx.rules else "Follow standard conventions."
    arch_block = f"\n\n## Architecture\n{sanitize_multiline(ctx.architecture)}" if ctx.architecture else ""
    custom_block = render_custom_markdown_sections(ctx)

    return f"""# Cursor Rules: {ctx.name}

## Stack & Environment
{sanitize_multiline(ctx.stack)}

## Build & Test Commands
```bash
{cleaned_commands}
```

## Style & Architecture
{sanitize_multiline(ctx.style)}

## Rules & Prohibitions
- {rules_text}
- Prohibited zones: {sanitize_multiline(ctx.restricted)}{arch_block}{custom_block}
""".strip() + "\n"


def render_windsurf_rules(ctx: AgentContext) -> str:
    """Render .windsurfrules for Windsurf IDE (Cascade agent)."""
    cleaned_commands = sanitize_multiline(ctx.commands)
    rules_text = sanitize_multiline(ctx.rules) if ctx.rules else "Follow project conventions."
    arch_block = f"\n\n## Structure\n{sanitize_multiline(ctx.architecture)}" if ctx.architecture else ""
    custom_block = render_custom_markdown_sections(ctx)

    return f"""# Windsurf Rules: {ctx.name}

## Project Overview
- **Tech Stack**: {sanitize_multiline(ctx.stack)}
- **Directives**: {rules_text}

## Commands
```bash
{cleaned_commands}
```

## Style & Guardrails
- **Code Style**: {sanitize_multiline(ctx.style)}
- **Restricted Paths**: {sanitize_multiline(ctx.restricted)}{arch_block}{custom_block}
""".strip() + "\n"


def render_cline_rules(ctx: AgentContext) -> str:
    """Render .clinerules for Cline / Roo-Code autonomous tasks."""
    cleaned_commands = sanitize_multiline(ctx.commands)
    rules_text = sanitize_multiline(ctx.rules) if ctx.rules else "Follow repository patterns."
    arch_block = f"\n\n## Architecture\n{sanitize_multiline(ctx.architecture)}" if ctx.architecture else ""
    git_block = f"\n\n## Git Conventions\n{sanitize_multiline(ctx.git_conventions)}" if ctx.git_conventions else ""
    custom_block = render_custom_markdown_sections(ctx)

    return f"""# Cline Operational Guidelines: {ctx.name}

## Tech Stack
{sanitize_multiline(ctx.stack)}

## Verification Commands
Always verify modifications with:
```bash
{cleaned_commands}
```

## Operational Rules & Guardrails
- {rules_text}
- Prohibited zones / files: {sanitize_multiline(ctx.restricted)}
- Code style: {sanitize_multiline(ctx.style)}{arch_block}{git_block}{custom_block}
""".strip() + "\n"


def render_aider_conventions(ctx: AgentContext) -> str:
    """Render CONVENTIONS.md for Aider AI paired programming."""
    cleaned_commands = sanitize_multiline(ctx.commands)
    rules_text = sanitize_multiline(ctx.rules) if ctx.rules else "Follow standard conventions."
    arch_block = f"\n\n## Architecture\n{sanitize_multiline(ctx.architecture)}" if ctx.architecture else ""
    git_block = f"\n\n## Git Conventions\n{sanitize_multiline(ctx.git_conventions)}" if ctx.git_conventions else ""
    custom_block = render_custom_markdown_sections(ctx)

    return f"""# Coding Conventions & Project Rules: {ctx.name}

## Build & Test Commands
```bash
{cleaned_commands}
```

## Stack
{sanitize_multiline(ctx.stack)}

## Style & Guidelines
- {sanitize_multiline(ctx.style)}
- {rules_text}
- **Restricted**: {sanitize_multiline(ctx.restricted)}{arch_block}{git_block}{custom_block}
""".strip() + "\n"


# ---------------------------------------------------------------------------
# Target Definitions & Profile Resolution
# ---------------------------------------------------------------------------

TARGET_REGISTRY: Dict[str, Tuple[str, Callable[[AgentContext], str]]] = {
    "antigravity": ("ANTIGRAVITY_PROMPT.md", render_antigravity_prompt),
    "agents": ("AGENTS.md", render_agents_md),
    "claude": ("CLAUDE.md", render_claude_md),
    "copilot": (".github/copilot-instructions.md", render_copilot_instructions),
    "cursor_mdc": (".cursor/rules/project-instructions.mdc", render_cursor_mdc),
    "cursorrules": (".cursorrules", render_cursorrules),
    "windsurf": (".windsurfrules", render_windsurf_rules),
    "cline": (".clinerules", render_cline_rules),
    "aider": ("CONVENTIONS.md", render_aider_conventions),
}


def find_profile_path(profile_identifier: str) -> Optional[Path]:
    """
    Search for a preference profile by name or file path.
    Looks in:
    1. Direct file path (as provided)
    2. Bundled profiles/ directory relative to script root
    3. ./profiles/ relative to cwd
    4. ~/.cadre/profiles/ or ~/.cadre/preferences.json
    """
    cleaned = profile_identifier.strip()
    if not cleaned:
        return None

    # Check direct path
    direct = Path(cleaned)
    if direct.is_file():
        return direct
    if not cleaned.endswith(".json"):
        direct_json = Path(f"{cleaned}.json")
        if direct_json.is_file():
            return direct_json

    # Check script-relative profiles/
    script_dir = Path(__file__).resolve().parent
    repo_profiles = script_dir.parent / "profiles" / f"{cleaned}.json"
    if repo_profiles.is_file():
        return repo_profiles

    # Check cwd profiles/
    cwd_profiles = Path.cwd() / "profiles" / f"{cleaned}.json"
    if cwd_profiles.is_file():
        return cwd_profiles

    # Check user home ~/.cadre/
    user_cadre = Path.home() / ".cadre" / "profiles" / f"{cleaned}.json"
    if user_cadre.is_file():
        return user_cadre

    user_pref = Path.home() / ".cadre" / "preferences.json"
    if cleaned in ("default", "user", "preferences") and user_pref.is_file():
        return user_pref

    return None


def load_json_file(path: Path) -> Dict[str, Any]:
    """Load and parse a JSON file."""
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def merge_profile_data(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    Deep-merge two preference dictionaries.
    String fields (rules, style) can be concatenated if distinct; custom sections are merged.
    """
    merged = dict(base)

    for k, v in override.items():
        if v is None:
            continue
        if k == "custom_sections" and isinstance(v, dict):
            existing_custom = merged.get("custom_sections", {})
            if not isinstance(existing_custom, dict):
                existing_custom = {}
            new_custom = dict(existing_custom)
            new_custom.update(v)
            merged["custom_sections"] = new_custom
        elif k in ("rules", "style", "git_conventions") and k in merged and merged[k] and v:
            # Combine rules, style, or git conventions if different
            base_val = str(merged[k]).strip()
            override_val = str(v).strip()
            if base_val and override_val and base_val != override_val:
                merged[k] = f"{base_val}\n{override_val}"
            else:
                merged[k] = override_val or base_val
        elif k == "restricted" and k in merged and merged[k] and v:
            # Merge restricted paths without duplication
            base_tokens = [t.strip() for t in str(merged[k]).split(",") if t.strip() and t.strip() != "None"]
            override_tokens = [t.strip() for t in str(v).split(",") if t.strip() and t.strip() != "None"]
            combined = []
            for t in base_tokens + override_tokens:
                if t not in combined:
                    combined.append(t)
            merged[k] = ", ".join(combined) if combined else "None"
        else:
            merged[k] = v

    return merged


def resolve_profiles(profile_names: Sequence[str]) -> Dict[str, Any]:
    """Resolve and compose a sequence of profile names or paths into a single merged dict."""
    composed: Dict[str, Any] = {}
    for name in profile_names:
        name = name.strip()
        if not name:
            continue
        path = find_profile_path(name)
        if not path:
            raise FileNotFoundError(
                f"Preference profile '{name}' not found. Searched local paths and bundled profiles/."
            )
        data = load_json_file(path)
        # Recursively handle 'extends' inside the profile itself
        if "extends" in data:
            nested_names = data["extends"] if isinstance(data["extends"], list) else [str(data["extends"])]
            nested_data = resolve_profiles(nested_names)
            data = merge_profile_data(nested_data, data)
        composed = merge_profile_data(composed, data)
    return composed


def find_default_config() -> Optional[Path]:
    """Find the default configuration file in standard repository locations."""
    candidates = [
        Path("cadre.config.json"),
        Path(".cadre/config.json"),
        Path("agent-config.json"),
    ]
    for p in candidates:
        if p.is_file():
            return p
    return None


def build_context(
    cli_args: argparse.Namespace,
    file_config: Dict[str, Any],
    profile_data: Dict[str, Any],
) -> AgentContext:
    """
    Merge configuration with precedence:
    CLI Flags > Environment Variables (INPUT_*) > Repo Config > Composed Profiles > Defaults.
    """
    merged_base = merge_profile_data(profile_data, file_config)

    def resolve_field(arg_val: Optional[str], env_key: str, config_key: str, default: str) -> str:
        if arg_val is not None:
            return arg_val
        env_val = os.getenv(env_key)
        if env_val is not None and env_val.strip() != "":
            return env_val
        if config_key in merged_base and merged_base[config_key] is not None:
            return str(merged_base[config_key])
        return default

    custom = merged_base.get("custom_sections", {})
    if not isinstance(custom, dict):
        custom = {}

    return AgentContext(
        name=resolve_field(cli_args.name, "INPUT_NAME", "name", "Project"),
        stack=resolve_field(cli_args.stack, "INPUT_STACK", "stack", "N/A"),
        commands=resolve_field(cli_args.commands, "INPUT_COMMANDS", "commands", "make test"),
        style=resolve_field(cli_args.style, "INPUT_STYLE", "style", "Follow standard idiomatic conventions."),
        restricted=resolve_field(cli_args.restricted, "INPUT_RESTRICTED", "restricted", "None"),
        rules=resolve_field(cli_args.rules, "INPUT_RULES", "rules", ""),
        architecture=resolve_field(cli_args.architecture, "INPUT_ARCHITECTURE", "architecture", ""),
        git_conventions=resolve_field(
            cli_args.git_conventions,
            "INPUT_GIT_CONVENTIONS",
            "git_conventions",
            "Follow conventional commit format (feat:, fix:, refactor:, test:, chore:).",
        ),
        custom_sections=custom,
    )


def generate_targets(
    ctx: AgentContext,
    target_names: Optional[List[str]] = None,
) -> Dict[str, Tuple[str, str]]:
    """
    Render target files. Returns a dictionary mapping target key to (relative_path, rendered_content).
    """
    if not target_names or "all" in target_names:
        selected_targets = TARGET_REGISTRY
    else:
        invalid = [t for t in target_names if t not in TARGET_REGISTRY]
        if invalid:
            raise ValueError(f"Invalid target(s): {', '.join(invalid)}. Available: {', '.join(TARGET_REGISTRY.keys())}")
        selected_targets = {k: TARGET_REGISTRY[k] for k in target_names}

    results: Dict[str, Tuple[str, str]] = {}
    for key, (rel_path, render_fn) in selected_targets.items():
        results[key] = (rel_path, render_fn(ctx))

    return results


def write_rendered_files(
    rendered: Dict[str, Tuple[str, str]],
    output_dir: Path,
    dry_run: bool = False,
) -> List[Path]:
    """Write rendered contents to destination files atomically or print in dry-run mode."""
    written: List[Path] = []
    for key, (rel_path, content) in rendered.items():
        target_path = output_dir / rel_path
        if dry_run:
            print(f"[DRY-RUN] Target '{key}' -> {target_path}")
            print("--- Content Preview (first 5 lines) ---")
            for line in content.splitlines()[:5]:
                print(f"  {line}")
            print("---")
        else:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            target_path.write_text(content, encoding="utf-8")
            written.append(target_path)
            print(f"Generated: {target_path}")
    return written


def parse_arguments(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Cadre: AI Agent Context & Preference Scaffold Generator",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--config",
        "-c",
        type=Path,
        default=find_default_config(),
        help="Path to JSON configuration file (e.g. cadre.config.json)",
    )
    parser.add_argument(
        "--profiles",
        "-p",
        default=os.getenv("INPUT_PROFILES", ""),
        help="Comma-separated list of preference profiles to compose (e.g. 'clean-code,python-strict')",
    )
    parser.add_argument("--name", default=None, help="Project Name")
    parser.add_argument("--stack", default=None, help="Primary Tech Stack & Runtime")
    parser.add_argument("--commands", default=None, help="Build, Test, and Verification Commands")
    parser.add_argument("--style", default=None, help="Code Style and Formatting Conventions")
    parser.add_argument("--restricted", default=None, help="Restricted Paths & Guardrails")
    parser.add_argument("--rules", default=None, help="Operational & Architecture Directives")
    parser.add_argument("--architecture", default=None, help="Repository Structure & Directory Layout")
    parser.add_argument("--git-conventions", default=None, help="Git Commit & Branching Conventions")
    parser.add_argument(
        "--targets",
        "-t",
        default=os.getenv("INPUT_TARGETS", "all"),
        help=f"Comma-separated list of targets to generate, or 'all'. Options: {', '.join(TARGET_REGISTRY.keys())}",
    )
    parser.add_argument(
        "--output-dir",
        "-o",
        type=Path,
        default=Path(os.getenv("INPUT_OUTPUT_DIR", ".")),
        help="Target output root directory",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview generated files without writing them to disk",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    """Main CLI entrypoint."""
    args = parse_arguments(argv)

    file_config: Dict[str, Any] = {}
    if args.config:
        try:
            file_config = load_json_file(args.config)
        except Exception as e:
            print(f"Error loading configuration file '{args.config}': {e}", file=sys.stderr)
            return 1

    # Resolve profiles from CLI flags and/or repo config 'extends' / 'profiles'
    profile_names: List[str] = []
    if "extends" in file_config:
        extends_val = file_config["extends"]
        if isinstance(extends_val, list):
            profile_names.extend([str(x) for x in extends_val])
        elif isinstance(extends_val, str):
            profile_names.append(extends_val)

    if "profiles" in file_config and isinstance(file_config["profiles"], list):
        profile_names.extend([str(x) for x in file_config["profiles"]])

    if args.profiles:
        profile_names.extend([p.strip() for p in args.profiles.split(",") if p.strip()])

    profile_data: Dict[str, Any] = {}
    if profile_names:
        try:
            profile_data = resolve_profiles(profile_names)
        except Exception as e:
            print(f"Error resolving profiles: {e}", file=sys.stderr)
            return 1

    ctx = build_context(args, file_config, profile_data)

    targets_raw = [t.strip() for t in args.targets.split(",") if t.strip()]
    try:
        rendered = generate_targets(ctx, targets_raw)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    out_dir = args.output_dir.resolve()
    write_rendered_files(rendered, out_dir, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
