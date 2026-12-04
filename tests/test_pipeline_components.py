"""Integration and unit tests for ingestion, validation, and preprocessing."""

import zipfile
from pathlib import Path

import pandas as pd
import pytest
from openpyxl import Workbook

from main import run_stage
from src.components.data_ingestion import DataIngestion
from src.components.data_preprocessor import DataPreprocessor
from src.components.data_validation import DataValidation
from src.exceptions import AppException


def _build_sample_workbook_zip(zip_path: Path) -> None:
    """Create a minimal two-sheet Online Retail II Excel workbook inside a ZIP."""
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    xlsx_path = zip_path.parent / "online_retail_II.xlsx"

    wb = Workbook()
    ws1 = wb.active
    ws1.title = "Year 2009-2010"
    headers = [
        "Invoice",
        "StockCode",
        "Description",
        "Quantity",
        "InvoiceDate",
        "Price",
        "Customer ID",
        "Country",
    ]
    ws1.append(headers)
    ws1.append(
        [
            "489434",
            "85048",
            "15CM CHRISTMAS GLASS BALL",
            12,
            "2009-12-01 07:45:00",
            6.95,
            13085,
            "United Kingdom",
        ]
    )
    # Cancelled invoice ('C*') -- should be dropped during preprocessing
    ws1.append(
        [
            "C489449",
            "22087",
            "PAPER BUNTING",
            -12,
            "2009-12-01 10:52:00",
            2.95,
            16321,
            "Australia",
        ]
    )
    # Null Customer ID -- should be dropped during preprocessing
    ws1.append(
        [
            "489450",
            "22088",
            "GUEST ITEM",
            4,
            "2009-12-01 11:00:00",
            1.50,
            None,
            "United Kingdom",
        ]
    )

    ws2 = wb.create_sheet(title="Year 2010-2011")
    ws2.append(headers)
    # Complimentary 0.0 price row -- kept in processed, excluded from final
    ws2.append(
        [
            "536365",
            "85123A",
            "PROMO GIFT",
            2,
            "2010-12-01 08:26:00",
            0.0,
            17850,
            "United Kingdom",
        ]
    )
    # Valid positive purchase + bad-debt 'A*' adjustment row
    ws2.append(
        [
            "536366",
            "22633",
            "HAND WARMER",
            6,
            "2010-12-01 08:28:00",
            1.85,
            17850,
            "France",
        ]
    )
    ws2.append(
        [
            "A563185",
            "B",
            "Adjust bad debt",
            1,
            "2011-08-12 14:50:00",
            -11062.06,
            14000,
            "United Kingdom",
        ]
    )
    wb.save(xlsx_path)

    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.write(xlsx_path, arcname="online_retail_II.xlsx")
    xlsx_path.unlink()


def test_end_to_end_ingestion_validation_and_preprocessing(
    sample_configs_and_schema: tuple[Path, Path, Path],
) -> None:
    config_path, schema_path, data_root = sample_configs_and_schema
    external_zip = data_root / "external" / "online_retail_ii.zip"
    _build_sample_workbook_zip(external_zip)

    # Stage 01: Ingestion (uses cached zip since download_status=False)
    ingestion = DataIngestion(config_path=config_path)
    assert ingestion.download_data() == external_zip
    saved_csvs = ingestion.save_dataset()
    assert [p.name for p in saved_csvs] == [
        "year_2009_2010.csv",
        "year_2010_2011.csv",
    ]

    # Stage 02: Validation
    validator = DataValidation(config_path=config_path, schema_path=schema_path)
    assert validator.validate_all_files() is True

    # Stage 03: Preprocessing
    preprocessor = DataPreprocessor(config_path=config_path)
    processed_path, final_path = preprocessor.save_processed_data()

    clean_df = pd.read_csv(processed_path)
    final_df = pd.read_csv(final_path)

    # Processed keeps valid numeric non-cancelled rows with Customer ID (3 rows)
    assert len(clean_df) == 3
    assert list(clean_df.columns) == [
        "invoice_no",
        "stock_code",
        "customer_id",
        "invoice_date",
        "invoice_time",
        "description",
        "country",
        "quantity",
        "price",
    ]

    # Final keeps strictly positive sales_amount > 0 (drops 0.0 promo row -> 2 rows)
    assert len(final_df) == 2
    assert list(final_df.columns) == [
        "invoice_no",
        "customer_id",
        "invoice_date",
        "country",
        "quantity",
        "sales_amount",
    ]
    assert final_df["sales_amount"].tolist() == [83.4, 11.1]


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
