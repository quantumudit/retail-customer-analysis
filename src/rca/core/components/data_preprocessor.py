"""Data preprocessing component for cleaning and shaping retail transactions."""

from pathlib import Path

import pandas as pd

from rca.shared.config import read_yaml
from rca.shared.constants import CONFIGS
from rca.shared.exceptions import AppException
from rca.shared.helpers import create_directories
from rca.shared.logger import logger


class DataPreprocessor:
    """Consolidates interim CSVs and produces cleaned and analysis-ready datasets."""

    def __init__(self, config_path: str | Path = CONFIGS) -> None:
        """Initialize input and output paths from ``config/configs.yaml``."""
        self.configs = read_yaml(config_path).data_preprocessor
        self.interim_dir = Path(self.configs.interim_dir)
        self.processed_path = Path(self.configs.processed_path)
        self.final_path = Path(self.configs.final_path)

    def combine_data(self) -> pd.DataFrame:
        """Read and concatenate all interim CSV files in deterministic order.

        Raises:
            AppException: If no CSV files exist or reading/concatenation fails.

        Returns:
            Consolidated raw DataFrame across all interim sheets.
        """
        try:
            csv_files = sorted(self.interim_dir.glob("*.csv"))
            if not csv_files:
                raise FileNotFoundError(
                    f"No interim CSV files found in: {self.interim_dir}"
                )

            logger.info("Reading {} interim CSV file(s)", len(csv_files))
            dataframes = [
                pd.read_csv(
                    csv_filepath,
                    header=0,
                    encoding="utf-8",
                    parse_dates=["InvoiceDate"],
                    low_memory=False,
                )
                for csv_filepath in csv_files
            ]

            logger.info("Combining interim CSV files into consolidated DataFrame")
            return pd.concat(dataframes, ignore_index=True, axis=0)
        except AppException:
            raise
        except Exception as e:
            err = AppException("Failed to combine interim CSV files", original=e)
            err.log()
            raise err from e

    @staticmethod
    def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Clean raw retail rows and derive the analysis-ready transaction table.

        Transformations:
            1. Drop rows containing any null value (primarily missing Customer ID).
            2. Remove cancelled ('C*') or non-numeric adjustment invoices.
            3. Split ``InvoiceDate`` into ``invoice_date`` and ``invoice_time``.
            4. Cast column dtypes and normalize names to ``snake_case``.
            5. Compute ``sales_amount = round(price * quantity, 2)`` and filter
               to ``sales_amount > 0`` for the final analysis table.

        Args:
            df: Consolidated raw transaction DataFrame.

        Returns:
            A ``(clean_df, analysis_df)`` tuple corresponding to the ``processed``
            and ``final`` dataset layers.
        """
        # 1. Drop rows with missing values
        df = df.dropna(axis=0, how="any").copy()

        # 2. Exclude cancelled ('C*') and any non-numeric adjustment invoice codes
        invoice_str = df["Invoice"].astype(str).str.strip()
        df = df[
            ~invoice_str.str.upper().str.startswith("C") & invoice_str.str.isdigit()
        ].copy()

        # 3. Ensure InvoiceDate is datetime, then split into calendar date and time
        invoice_ts = pd.to_datetime(df["InvoiceDate"])
        df["invoice_date"] = invoice_ts.dt.normalize()
        df["invoice_time"] = invoice_ts.dt.time
        df = df.drop(columns="InvoiceDate")

        # 4. Cast column dtypes and rename to snake_case
        df = df.astype(
            {
                "Invoice": "int32",
                "Customer ID": "int32",
                "StockCode": "string",
                "Description": "string",
                "Country": "string",
                "invoice_date": "datetime64[ns]",
            }
        ).rename(
            columns={
                "Invoice": "invoice_no",
                "StockCode": "stock_code",
                "Description": "description",
                "Quantity": "quantity",
                "Price": "price",
                "Customer ID": "customer_id",
                "Country": "country",
            }
        )

        rearranged_cols = [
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
        clean_df = df.reindex(columns=rearranged_cols).reset_index(drop=True)

        # 5. Build positive-revenue table for customer cohort and sales analysis
        analysis_df = clean_df.copy(deep=True)
        analysis_df["sales_amount"] = (
            analysis_df["price"] * analysis_df["quantity"]
        ).round(2)
        analysis_df = analysis_df[analysis_df["sales_amount"] > 0]

        analysis_cols = [
            "invoice_no",
            "customer_id",
            "invoice_date",
            "country",
            "quantity",
            "sales_amount",
        ]
        analysis_df = analysis_df[analysis_cols].reset_index(drop=True)

        return clean_df, analysis_df

    def save_processed_data(self) -> tuple[Path, Path]:
        """Run consolidation and cleaning, saving processed and final CSVs.

        Raises:
            AppException: If combining, cleaning, or writing CSV files fails.

        Returns:
            Tuple of ``(processed_path, final_path)`` written to disk.
        """
        create_directories([self.processed_path.parent, self.final_path.parent])
        combined_df = self.combine_data()

        try:
            logger.info(
                "Cleaning consolidated DataFrame ({:,} raw rows)", len(combined_df)
            )
            clean_df, final_df = self.clean_data(combined_df)

            logger.info(
                "Writing processed ({:,} rows) and final ({:,} rows) CSVs",
                len(clean_df),
                len(final_df),
            )
            clean_df.to_csv(
                self.processed_path, index=False, encoding="utf-8", header=True
            )
            final_df.to_csv(self.final_path, index=False, encoding="utf-8", header=True)
            logger.success(
                "Saved processed -> {} | final -> {}",
                self.processed_path,
                self.final_path,
            )
            return self.processed_path, self.final_path
        except AppException:
            raise
        except Exception as e:
            err = AppException("Failed to clean and save processed data", original=e)
            err.log()
            raise err from e
