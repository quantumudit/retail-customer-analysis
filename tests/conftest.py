"""Shared pytest fixtures and session cleanup."""

from collections.abc import Generator
from pathlib import Path

import pytest
import yaml

from rca.shared.logger import LOG_FILE_PATH, logger


@pytest.fixture(scope="session", autouse=True)
def cleanup_session_log_file() -> Generator[None]:
    """Remove the timestamped log file created during the test session."""
    yield
    logger.remove()
    if LOG_FILE_PATH.exists():
        LOG_FILE_PATH.unlink(missing_ok=True)


@pytest.fixture
def sample_configs_and_schema(tmp_path: Path) -> tuple[Path, Path, Path]:
    """Create isolated configs.yaml and schema.yaml pointing into tmp_path."""
    data_root = tmp_path / "data"
    configs = {
        "data_ingestion": {
            "data_url": "https://example.com/online_retail_ii.zip",
            "user_agent": "pytest-agent",
            "timeout": 10,
            "download_status": False,
            "external_path": str(data_root / "external" / "online_retail_ii.zip"),
            "raw_dir": str(data_root / "raw"),
            "interim_dir": str(data_root / "interim"),
        },
        "data_validation": {
            "interim_dir": str(data_root / "interim"),
        },
        "data_preprocessor": {
            "interim_dir": str(data_root / "interim"),
            "processed_path": str(data_root / "processed" / "online_retail_data.csv"),
            "final_path": str(data_root / "final" / "online_retail.csv"),
        },
    }
    schema = {
        "data_columns": {
            "Invoice": "str",
            "StockCode": "str",
            "Description": "str",
            "Quantity": "int64",
            "InvoiceDate": "str",
            "Price": "float64",
            "Customer ID": "float64",
            "Country": "str",
        }
    }

    config_path = tmp_path / "configs.yaml"
    schema_path = tmp_path / "schema.yaml"
    config_path.write_text(yaml.safe_dump(configs), encoding="utf-8")
    schema_path.write_text(yaml.safe_dump(schema), encoding="utf-8")
    return config_path, schema_path, data_root
