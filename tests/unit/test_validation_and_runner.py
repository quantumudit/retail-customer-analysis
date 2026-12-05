"""Unit tests for ETL component validation rules and stage runner."""

import zipfile
from pathlib import Path

import pandas as pd
import pytest

from rca.core.components.data_ingestion import DataIngestion
from rca.core.components.data_validation import DataValidation
from rca.core.pipelines.runner import run_stage
from rca.shared.exceptions import AppException


def test_validation_rejects_schema_and_dtype_errors(
    sample_configs_and_schema: tuple[Path, Path, Path],
) -> None:
    config_path, schema_path, _ = sample_configs_and_schema
    validator = DataValidation(config_path=config_path, schema_path=schema_path)

    # Empty DataFrame
    with pytest.raises(ValueError, match="empty"):
        validator.validate_dataframe(pd.DataFrame(), source_name="empty.csv")

    # Missing column
    bad_cols_df = pd.DataFrame({"Invoice": ["489434"], "Quantity": [1]})
    with pytest.raises(ValueError, match="Column mismatch"):
        validator.validate_dataframe(bad_cols_df, source_name="missing.csv")

    # Wrong dtype for Quantity (string instead of integer)
    bad_dtype_df = pd.DataFrame(
        {
            "Invoice": ["489434"],
            "StockCode": ["85048"],
            "Description": ["ITEM"],
            "Quantity": ["twelve"],
            "InvoiceDate": ["2009-12-01 07:45:00"],
            "Price": [6.95],
            "Customer ID": [13085.0],
            "Country": ["United Kingdom"],
        }
    )
    with pytest.raises(ValueError, match="Dtype mismatch"):
        validator.validate_dataframe(bad_dtype_df, source_name="bad_dtype.csv")


def test_ingestion_raises_when_zip_has_no_excel(
    sample_configs_and_schema: tuple[Path, Path, Path],
) -> None:
    config_path, _, data_root = sample_configs_and_schema
    external_zip = data_root / "external" / "online_retail_ii.zip"
    external_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(external_zip, "w") as zf:
        zf.writestr("readme.txt", "no excel here")

    ingestion = DataIngestion(config_path=config_path)
    with pytest.raises(AppException, match="No .xlsx workbook found"):
        ingestion.save_dataset()


def test_run_stage_executes_and_wraps_unexpected_errors() -> None:
    ran = False

    class DummyStage:
        def main(self) -> None:
            nonlocal ran
            ran = True

    run_stage("Dummy Stage", DummyStage())
    assert ran is True

    class BrokenStage:
        def main(self) -> None:
            raise RuntimeError("boom")

    with pytest.raises(AppException, match="Broken Stage failed"):
        run_stage("Broken Stage", BrokenStage())
