"""Project-wide file path constants."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CONFIGS = PROJECT_ROOT / "config" / "configs.yaml"
SCHEMA = PROJECT_ROOT / "config" / "schema.yaml"
