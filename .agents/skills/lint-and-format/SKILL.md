---
name: lint-and-format
description: >-
  Runs ruff check --fix and ruff format across the project, then verifies the
  codebase is clean. Use when linting, formatting, or checking Python code
  quality and style. Don't use for Jupyter notebook structural checks (use the
  refactor-jupyter-notebook skill instead).
---

# Lint and Format

Run `ruff` across the workspace in the exact order below using `run_command`:

1. **Check current lint and format state:**
   ```powershell
   uv run ruff check . --output-format concise
   uv run ruff format --check .
   ```
   If both commands report no issues before any edits, state in one line that the project is already clean and stop.

2. **Auto-fix lint issues:**
   ```powershell
   uv run ruff check . --fix
   ```

3. **Format all files:**
   ```powershell
   uv run ruff format .
   ```

4. **Verify clean state (no remaining issues):**
   ```powershell
   uv run ruff check .
   uv run ruff format --check .
   ```

If Step 4 reports remaining issues that `--fix` cannot auto-correct (such as unused imports requiring manual judgment or naming violations), fix them directly or list each one with its file, line number, rule code, and concrete fix. Do not leave lint or formatting issues unresolved.
