"""Unit tests for shared config, helper utilities, constants, and exceptions."""

import zipfile
from pathlib import Path

import pytest

from rca.shared.config import read_yaml
from rca.shared.constants import CONFIGS, PROJECT_ROOT, SCHEMA
from rca.shared.exceptions import AppException, error_details, format_traceback
from rca.shared.helpers import create_directories, unzip_file


def test_default_config_and_schema_paths_exist() -> None:
    assert PROJECT_ROOT.is_dir()
    assert CONFIGS.is_file()
    assert SCHEMA.is_file()


def test_read_yaml_returns_box(tmp_path: Path) -> None:
    yaml_file = tmp_path / "sample.yaml"
    yaml_file.write_text("pipeline:\n  timeout: 30\n", encoding="utf-8")

    result = read_yaml(yaml_file)
    assert result.pipeline.timeout == 30


def test_read_yaml_raises_on_missing_or_invalid_file(tmp_path: Path) -> None:
    with pytest.raises(AppException, match="Failed to read YAML file"):
        read_yaml(tmp_path / "nonexistent.yaml")

    list_yaml = tmp_path / "list.yaml"
    list_yaml.write_text("- item1\n- item2\n", encoding="utf-8")
    with pytest.raises(AppException, match="YAML file must contain a mapping"):
        read_yaml(list_yaml)


def test_create_directories_and_unzip_file(tmp_path: Path) -> None:
    nested = tmp_path / "a" / "b"
    create_directories([nested], verbose=False)
    assert nested.is_dir()

    zip_path = tmp_path / "archive.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("b.txt", "two")
        zf.writestr("a.txt", "one")

    extract_dir = tmp_path / "extracted"
    files = unzip_file(zip_path, extract_dir)
    assert files == ["a.txt", "b.txt"]
    assert (extract_dir / "a.txt").read_text(encoding="utf-8") == "one"


def test_unzip_file_raises_on_corrupt_archive(tmp_path: Path) -> None:
    bad_zip = tmp_path / "corrupt.zip"
    bad_zip.write_text("not a zip archive", encoding="utf-8")
    with pytest.raises(AppException, match="Failed to unzip file"):
        unzip_file(bad_zip, tmp_path / "out")


def test_app_exception_preserves_message_and_traceback() -> None:
    try:
        int("invalid_int")
    except ValueError as exc:
        app_err = AppException("Parsing invoice failed", original=exc)
        app_err.log("WARNING")

        text = str(app_err)
        assert "Parsing invoice failed" in text
        assert "ValueError" in text
        assert "test_app_exception_preserves_message_and_traceback" in error_details(
            exc
        )
        assert "ValueError" in format_traceback(exc)

    plain = AppException("Standalone validation warning")
    assert str(plain) == "Standalone validation warning"
