"""Shared filesystem and YAML configuration utilities."""

import zipfile
from collections.abc import Iterable
from pathlib import Path

import yaml
from box import Box

from src.exceptions import AppException
from src.logger import logger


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


def create_directories(dir_paths: Iterable[str | Path], verbose: bool = True) -> None:
    """Create one or more directories (including parents) if they do not exist.

    Args:
        dir_paths: Iterable of directory paths to create.
        verbose: Whether to log each created/verified directory path.
    """
    for path in dir_paths:
        resolved = Path(path)
        resolved.mkdir(parents=True, exist_ok=True)
        if verbose:
            logger.info("Directory ensured at: {}", resolved)


def unzip_file(zipfile_path: str | Path, unzip_dir: str | Path) -> list[str]:
    """Extract all members of a ZIP archive into the target directory.

    Args:
        zipfile_path: Path to the source .zip file.
        unzip_dir: Destination directory for extracted files.

    Raises:
        AppException: If the archive is missing, corrupt, or extraction fails.

    Returns:
        Sorted list of filenames present in ``unzip_dir`` after extraction.
    """
    src_zip = Path(zipfile_path)
    dest_dir = Path(unzip_dir)
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(src_zip, "r") as zf:
            zf.extractall(path=dest_dir)
        return sorted(item.name for item in dest_dir.iterdir())
    except Exception as e:
        err = AppException(f"Failed to unzip file: {src_zip}", original=e)
        err.log()
        raise err from e
