---
name: cadre
description: Generate tailored AI agent instruction and guideline files (AGENTS.md, CLAUDE.md, Cursor rules, Copilot instructions, etc.) for any repository based on composable user coding preferences and profiles.
---

# Cadre Skill: AI Agent Context & Preference Scaffolder

Cadre empowers any AI agent (Claude Code CLI, Cursor, Cline, Copilot, Antigravity, OpenAI/ChatGPT, Aider) to generate and maintain standardized, tool-specific repository guideline files tailored to the user's coding standards.

Similar to tools like `graphify`, Cadre can be executed by an AI agent to scaffold or update instructions across any repository.

---

## 🎯 When to Use This Skill

Activate or invoke this skill when:
- Setting up a new repository and wanting AI agents to follow specific coding, testing, and architectural conventions.
- Standardizing agent instructions (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.cursor/rules/*.mdc`, `.github/copilot-instructions.md`, `.windsurfrules`, `.clinerules`, `CONVENTIONS.md`).
- A user shares their personal coding preferences (e.g., "I like strict TypeScript, TDD, and clean code") and wants their project configured for AI assistance.

---

## 🧩 Preset Preference Profiles

Cadre includes modular, composable preference profiles in `profiles/`:

| Profile | Focus & Key Directives |
| :--- | :--- |
| `clean-code` | High readability, SOLID/DRY principles, small atomic diffs, minimal boilerplate. |
| `security-hardened` | Strict input validation, zero plaintext secrets, boundary checks, least-privilege. |
| `tdd` | Test-Driven Development, write tests before logic, high test coverage on critical paths. |
| `ai-governance` | Human-in-the-loop requirement, `Assisted-by: TOOL:MODEL` trailers, DCO sign-off. |
| `strict-git` | `<area>: <Summary>` commit subjects, default no body, 3-line max body, zero diff narration. |
| `c-systems` | C11/C99, 4-space indent, right-aligned pointers (`struct foo *ptr`), ASCII only, sparse why-comments. |
| `python-strict` | PEP 8, 100% type hints (mypy/pyright strict), pytest, ruff/black, stdlib preference. |
| `typescript-strict` | Strict mode (noImplicitAny, strictNullChecks), modern ESM, ESLint/Prettier, Vitest/Jest. |
| `rust-idiomatic` | Standard Rust API guidelines, explicit Result/Option, zero unwrap in prod, cargo clippy. |
| `go-idiomatic` | Effective Go idioms, explicit error handling, table-driven tests, race detection. |

Profiles can be composed together (e.g., combining `c-systems` + `strict-git` + `ai-governance`).

---

## 🤖 Agent Execution Workflow

When a user asks you to configure or update agent guidelines for a project, follow these steps:

### Step 1: Discover User Preferences & Project Stack
1. Check if the project already contains `cadre.config.json` or `.cadre/config.json`.
2. If not, ask the user (or confirm with them) their preferred:
   - Base language profile (`python-strict`, `typescript-strict`, `rust-idiomatic`, `go-idiomatic`, etc.)
   - Paradigm profiles (`clean-code`, `security-hardened`, `tdd`)
   - Custom build & test commands (e.g., `npm test`, `cargo test`, `pytest`)
   - Restricted paths or directories (e.g., `.env*`, `secrets/`, `dist/`)

### Step 2: Initialize or Update Configuration
Create or update `cadre.config.json` in the root of the project:

```json
{
  "extends": [
    "clean-code",
    "python-strict"
  ],
  "name": "MyProject",
  "commands": "pytest -v\nruff check .",
  "rules": "Custom architecture directive: use repository pattern.",
  "restricted": "secrets/, .env*",
  "architecture": "src/\n├── api/\n└── core/"
}
```

### Step 3: Run the Cadre Generator
Execute `scripts/render_agents.py` using Python (pure standard library, zero dependencies):

```bash
# Generate all target files using the config file
python scripts/render_agents.py --config cadre.config.json --output-dir .

# Or run with explicit profile composition via CLI flags
python scripts/render_agents.py --profiles clean-code,python-strict --name "MyProject" --output-dir .
```

### Step 4: Verify Generated Targets
Verify that the generated files match the project requirements:
- `AGENTS.md` (OpenAI / Open Agent convention)
- `CLAUDE.md` (Claude Code CLI)
- `.github/copilot-instructions.md` (GitHub Copilot)
- `.cursor/rules/project-instructions.mdc` & `.cursorrules` (Cursor IDE)
- `.windsurfrules` (Windsurf / Cascade)
- `.clinerules` (Cline / Roo-Code)
- `CONVENTIONS.md` (Aider)
- `ANTIGRAVITY_PROMPT.md` (Copy-paste prompt block)

---

## 🛠️ CLI Quick Reference

```bash
# Preview what will be generated without writing to disk
python scripts/render_agents.py --dry-run

# Compose specific profiles directly
python scripts/render_agents.py --profiles clean-code,tdd,typescript-strict --output-dir .

# Filter for specific agent targets only
python scripts/render_agents.py --targets agents,claude,cursor_mdc --output-dir .
```
