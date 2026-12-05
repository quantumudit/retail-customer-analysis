"""Data validation component for checking interim CSV schemas and types."""

from pathlib import Path

import pandas as pd

from rca.shared.config import read_yaml
from rca.shared.constants import CONFIGS, SCHEMA
from rca.shared.exceptions import AppException
from rca.shared.logger import logger


class DataValidation:
    """Validates interim retail CSV files against ``config/schema.yaml``."""

    def __init__(
        self,
        config_path: str | Path = CONFIGS,
        schema_path: str | Path = SCHEMA,
    ) -> None:
        """Load validation directory and expected column schema from YAML."""
        self.configs = read_yaml(config_path).data_validation
        self.expected_columns: dict[str, str] = dict(
            read_yaml(schema_path).data_columns
        )
        self.interim_dir = Path(self.configs.interim_dir)

    @staticmethod
    def _dtype_matches(series: pd.Series, expected_type: str) -> bool:
        """Check whether a pandas Series satisfies an expected schema dtype."""
        normalized = expected_type.strip().lower()
        if normalized in {"str", "string", "object"}:
            return bool(pd.api.types.is_string_dtype(series))
        if normalized in {"int", "int32", "int64"}:
            return bool(pd.api.types.is_integer_dtype(series))
        if normalized in {"float", "float32", "float64"}:
            return bool(
                pd.api.types.is_float_dtype(series)
                or pd.api.types.is_integer_dtype(series)
            )
        return str(series.dtype).lower() == normalized

    def validate_dataframe(self, df: pd.DataFrame, source_name: str = "<df>") -> bool:
        """Validate a single DataFrame against expected columns and dtypes.

        Args:
            df: Loaded interim DataFrame to validate.
            source_name: Label used in log and error messages.

        Raises:
            ValueError: If the DataFrame is empty, misses/adds columns, or has
                incompatible column data types.

        Returns:
            ``True`` when all schema checks pass.
        """
        if df.empty:
            raise ValueError(f"Interim dataset '{source_name}' is empty (0 rows).")

        actual_cols = list(df.columns)
        expected_cols = list(self.expected_columns.keys())

        missing = [c for c in expected_cols if c not in actual_cols]
        unexpected = [c for c in actual_cols if c not in expected_cols]
        if missing or unexpected:
            raise ValueError(
                f"Column mismatch in '{source_name}': "
                f"missing={missing}, unexpected={unexpected}"
            )

        type_mismatches: list[str] = []
        for col_name, expected_dtype in self.expected_columns.items():
            series = df[col_name]
            # Nominal IDs (Invoice, StockCode) parse as int when a file has only digits
            if col_name in {"Invoice", "StockCode"} and pd.api.types.is_integer_dtype(
                series
            ):
                continue
            if not self._dtype_matches(series, expected_dtype):
                type_mismatches.append(
                    f"{col_name} (expected {expected_dtype}, got {series.dtype})"
                )

        if type_mismatches:
            raise ValueError(
                f"Dtype mismatch in '{source_name}': {', '.join(type_mismatches)}"
            )

        return True

    def validate_all_files(self) -> bool:
        """Validate every ``.csv`` file present in ``interim_dir``.

        Raises:
            AppException: If the directory is missing, contains no CSV files,
                or any CSV fails schema validation.

        Returns:
            ``True`` when all interim CSV files pass validation.
        """
        try:
            if not self.interim_dir.exists():
                raise FileNotFoundError(
                    f"Interim directory does not exist: {self.interim_dir}"
                )

            csv_files = sorted(self.interim_dir.glob("*.csv"))
            if not csv_files:
                raise FileNotFoundError(
                    f"No interim CSV files found in: {self.interim_dir}"
                )

            for csv_path in csv_files:
                logger.info("Validating interim CSV: {}", csv_path)
                df = pd.read_csv(csv_path, encoding="utf-8", low_memory=False)
                self.validate_dataframe(df, source_name=csv_path.name)
                logger.success(
                    "Schema validated for {} ({:,} rows x {} cols)",
                    csv_path.name,
                    len(df),
                    df.shape[1],
                )

            return True
        except AppException:
            raise
        except Exception as e:
            err = AppException("Interim dataset validation failed", original=e)
            err.log()
            raise err from e
