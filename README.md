# Cadre

> **Universal AI Agent Context & Preference Scaffold (AI Agent Skill & CLI Engine)**

[![Test Generator Engine](https://github.com/your-org/cadre/actions/workflows/test-generator.yml/badge.svg)](https://github.com/your-org/cadre/actions/workflows/test-generator.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](https://www.python.org/)

**Cadre** is an agent-agnostic coding preference framework and AI Agent Skill (functioning similarly to tools like `graphify`). It allows developers and teams to define their coding standards, architectural guardrails, testing practices, and styling rules once using composable preference profiles, and automatically generates tailored markdown instruction files for **any AI coding assistant** (`AGENTS.md`, `CLAUDE.md`, Cursor rules, GitHub Copilot instructions, Windsurf, Cline, Aider, and Antigravity).

---

## 🎯 How Cadre Works

```
 ┌────────────────────────────────────────────────────────┐
 │            Composable Preference Profiles              │
 │   profiles/clean-code.json + profiles/python-strict   │
 └──────────────────────────┬─────────────────────────────┘
                            │
                            ▼
 ┌────────────────────────────────────────────────────────┐
 │           Repository Config (cadre.config.json)         │
 │          "extends": ["clean-code", "python-strict"]    │
 └──────────────────────────┬─────────────────────────────┘
                            │
           ┌────────────────┴────────────────┐
           ▼                                 ▼
   [ AI Agent Skill ]               [ Standalone CLI ]
 (SKILL.md / AI Agent)         (scripts/render_agents.py)
           │                                 │
           └────────────────┬────────────────┘
                            │
                            ▼
 ┌────────────────────────────────────────────────────────┐
 │           Tailored Multi-Agent Rule Files              │
 │  • AGENTS.md                  • .cursor/rules/*.mdc    │
 │  • CLAUDE.md                  • .windsurfrules         │
 │  • .github/copilot-...        • .clinerules            │
 │  • CONVENTIONS.md             • ANTIGRAVITY_PROMPT.md  │
 └────────────────────────────────────────────────────────┘
```

---

## 🤖 Using Cadre as an AI Agent Skill

Cadre is packaged with a native [`SKILL.md`](SKILL.md) specification. You can load Cadre into any AI agent environment (Claude Code CLI, Cursor, Cline, Copilot, Antigravity, OpenAI/ChatGPT):

1. **Ask your AI Agent**:
   > *"Configure AI agent guidelines for this repository using Cadre with clean-code and strict TypeScript preferences."*
2. The AI Agent reads [`SKILL.md`](SKILL.md), composes the relevant profiles from `profiles/`, writes `cadre.config.json`, and executes the generator to emit all tailored rule files.

---

## 🧩 Preset Preference Profiles

Cadre includes ready-to-use preference profiles in [`profiles/`](profiles/):

| Profile | Focus & Key Directives |
| :--- | :--- |
| [`clean-code`](profiles/clean-code.json) | High readability, SOLID/DRY principles, atomic diffs, minimal boilerplate. |
| [`security-hardened`](profiles/security-hardened.json) | Defense-in-depth, input validation, zero plaintext secrets, boundary checks. |
| [`tdd`](profiles/tdd.json) | Test-Driven Development, write tests before logic, high test coverage on critical paths. |
| [`ai-governance`](profiles/ai-governance.json) | Human-in-the-loop requirement, `Assisted-by: TOOL:MODEL` trailers, DCO sign-off. |
| [`strict-git`](profiles/strict-git.json) | Area-scoped commit subjects (`<area>: <Summary>`), default no body, 3-line max body. |
| [`c-systems`](profiles/c-systems.json) | C11/C99, 4-space indent, right-aligned pointers (`struct foo *ptr`), ASCII only, sparse why-comments. |
| [`python-strict`](profiles/python-strict.json) | PEP 8, 100% type hints (mypy/pyright strict), pytest, ruff/black formatting. |
| [`typescript-strict`](profiles/typescript-strict.json) | Strict mode (noImplicitAny, strictNullChecks), modern ESM, ESLint/Prettier, Vitest/Jest. |
| [`rust-idiomatic`](profiles/rust-idiomatic.json) | Standard Rust API guidelines, explicit Result/Option, zero unwrap in production. |
| [`go-idiomatic`](profiles/go-idiomatic.json) | Effective Go idioms, explicit error handling, table-driven tests, race detection. |

---

## 🚀 Quickstart

### 1. Repository Configuration (`cadre.config.json`)

Create a `cadre.config.json` in your repository:

```json
{
  "extends": [
    "clean-code",
    "security-hardened",
    "python-strict"
  ],
  "name": "MyProject",
  "commands": "pytest -v\nruff check .",
  "rules": "Use repository pattern for domain operations; avoid throwing raw exceptions.",
  "restricted": "secrets/, .env*, *.lock",
  "architecture": "src/\n├── api/\n└── core/",
  "custom_sections": {
    "api_standards": "All endpoints must follow RESTful standards and return standardized error envelopes."
  }
}
```

### 2. Run the Generator

Cadre uses **pure Python standard library** (zero dependencies, works immediately with Python 3.10+):

```bash
# Generate all target files using cadre.config.json
python scripts/render_agents.py

# Preview changes without writing to disk
python scripts/render_agents.py --dry-run

# Compose profiles on the fly via CLI
python scripts/render_agents.py \
  --profiles clean-code,tdd,typescript-strict \
  --name "FrontendApp" \
  --output-dir .
```

---

## 🎯 Target Platform Outputs

| Target Tool / Interface | Generated Path | Purpose & Specialized Standard |
| :--- | :--- | :--- |
| **OpenAI / Standard Agents** | `AGENTS.md` | Standardized agent instructions following open repository conventions. |
| **Claude Code CLI** | `CLAUDE.md` | Command-focused, token-efficient guidelines optimized for Claude Code CLI tool execution. |
| **Cursor IDE (Modern)** | `.cursor/rules/project-instructions.mdc` | Modern Cursor MDC rule with YAML frontmatter (`description`, `globs`, `alwaysApply`). |
| **Cursor (Legacy)** | `.cursorrules` | Traditional legacy `.cursorrules` fallback. |
| **GitHub Copilot** | `.github/copilot-instructions.md` | Workspace-level contextual guidance for Copilot Chat and inline completions. |
| **Windsurf IDE** | `.windsurfrules` | Context and execution rules for Windsurf's Cascade agent. |
| **Cline / Roo-Code** | `.clinerules` | Directives and tool boundaries for Cline autonomous workflows. |
| **Aider AI** | `CONVENTIONS.md` | Coding conventions and command specifications for Aider paired programming. |
| **Prompt Window / Web Chat** | `ANTIGRAVITY_PROMPT.md` | Copy-ready `<system_context>` prompt block for web interfaces (ChatGPT, Claude, Gemini, Antigravity). |

---

## ⚙️ Configuration Precedence

Cadre resolves configuration hierarchically:
$$\text{CLI Flags} > \text{Environment Variables } (\texttt{INPUT\_*}) > \text{Repo Config } (\texttt{cadre.config.json}) > \text{Profiles } (\texttt{profiles/}) > \text{Defaults}$$

---

## 🧪 Testing

Cadre includes a comprehensive automated unit test suite:

```bash
python -m unittest discover tests -v
```

CI runs automatically on push/PR via GitHub Actions across **Ubuntu, Windows, and macOS** against Python 3.10, 3.11, 3.12, and 3.13.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
