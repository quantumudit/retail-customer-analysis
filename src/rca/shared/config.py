"""Project-wide configuration loader utilities."""

from pathlib import Path

import yaml
from box import Box

from rca.shared.exceptions import AppException
from rca.shared.logger import logger


def read_yaml(yaml_path: str | Path) -> Box:
    """Read a YAML file and return its contents as a dot-accessible Box.

    Args:
        yaml_path: Path to the YAML configuration file.

    Raises:
        AppException: If the file cannot be read, is empty, or is invalid YAML.

    Returns:
        Parsed YAML mapping wrapped in a Box instance.
    """
    resolved_path = Path(yaml_path)
    try:
        with resolved_path.open("r", encoding="utf-8") as yf:
            raw_content = yaml.safe_load(yf)
        if not isinstance(raw_content, dict):
            raise ValueError(f"YAML file must contain a mapping: {resolved_path}")
        content = Box(raw_content)
        logger.info("YAML file loaded successfully: {}", resolved_path)
        return content
    except Exception as e:
        err = AppException(f"Failed to read YAML file: {resolved_path}", original=e)
        err.log()
        raise err from e
