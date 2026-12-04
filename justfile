set shell := ["pwsh", "-NoLogo", "-NoProfile", "-c"]

# Environment variables applied to all recipes
export PYTHONPATH := "."
export PYTHONIOENCODING := "utf-8"

# Default recipe - shows available commands when you run just with no args
default:
    @just --list

# Run the main ETL pipeline
run:
    uv run python main.py

# Run linter
lint:
    uv run ruff check .

# Run linter with auto-fixes
lint-fix:
    uv run ruff check . --fix

# Run formatter
format:
    uv run ruff format .

# Run linter and formatter
check: lint format

# Run test suite
test:
    uv run pytest

# Run pre-commit hooks manually across all tracked files
pre-commit:
    uv run pre-commit run --all-files

# Install pre-commit git hook locally
pre-commit-install:
    uv run pre-commit install

# Sync virtual environment dependencies with uv.lock
sync:
    uv sync

# Remove generated log files from logs/
clear-logs:
    if (Test-Path logs) { Remove-Item -Path "logs/*" -Recurse -Force; Write-Host "Cleared logs/" } else { Write-Host "No logs/ directory found" }
