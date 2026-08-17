# Claude Code Instructions: Cadre

## Essential Commands
```bash
python -m unittest discover tests -v
python scripts/render_agents.py --dry-run
```

## Tech Stack
Python 3.10+, Standard Library / Modern Tooling

## Guidelines & Constraints
- Keep functions small and focused on a single responsibility. Keep PRs and diffs atomic. Avoid dead code and unnecessary boilerplate.
Prefer Python standard library when feasible. Use explicit exception hierarchy rather than catching generic Exception.
Maintain pure standard library implementation with zero external runtime dependencies.
- **Style**: Write clean, readable, self-documenting code. Favor simplicity and modularity over clever abstractions. Follow DRY (Don't Repeat Yourself) and SOLID principles.
PEP 8 compliant, 100% type annotations (mypy/pyright strict), descriptive docstrings, snake_case functions/variables, PascalCase classes.
- **Restricted Areas**: __pycache__/, .pytest_cache/, .mypy_cache/, .ruff_cache/, dist/, build/, *.pyc

### Project Layout
cadre/
├── .github/workflows/          # GitHub Actions generation & test workflows
├── profiles/                   # Preset preference profiles (clean-code, tdd, python-strict, etc.)
├── scripts/                    # CLI engine and generators (render_agents.py)
├── tests/                      # Automated unit test suite
├── SKILL.md                    # Agent skill specification for AI assistants
├── cadre.config.json           # Repository preference configuration
├── README.md                   # Project documentation & quickstart
└── LICENSE                     # MIT License

### Git Conventions
Follow conventional commits format: feat:, fix:, refactor:, test:, chore:, docs:, perf:, build:, ci:.

## Code Quality Directives
Refactor before adding new complexity. Preserve existing public APIs and docstrings unless explicitly asked to modify them.

## Python Guidelines
Use dataclasses or pydantic for data structures. Avoid mutable default arguments in functions.

## Zero Dependency Directive
Never add external third-party dependencies to the runtime engine.

## Workflow Rules
1. Run tests before completing modifications.
2. Do not modify restricted paths or generate unrequested boilerplate.
3. Keep diffs focused and minimal.
