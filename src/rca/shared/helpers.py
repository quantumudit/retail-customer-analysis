"""Shared filesystem and archive helper functions."""

import zipfile
from collections.abc import Iterable
from pathlib import Path

from rca.shared.exceptions import AppException
from rca.shared.logger import logger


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
