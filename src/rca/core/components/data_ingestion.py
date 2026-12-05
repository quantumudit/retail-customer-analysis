"""Data ingestion component for downloading and extracting the retail dataset."""

import csv
import re
from pathlib import Path

import httpx
from openpyxl import load_workbook

from rca.shared.config import read_yaml
from rca.shared.constants import CONFIGS
from rca.shared.exceptions import AppException
from rca.shared.helpers import create_directories, unzip_file
from rca.shared.logger import logger


class DataIngestion:
    """Downloads the UCI Online Retail II archive and exports sheets to CSV."""

    def __init__(self, config_path: str | Path = CONFIGS) -> None:
        """Initialize ingestion settings from the YAML configuration file."""
        self.configs = read_yaml(config_path).data_ingestion

        # Source data settings
        self.data_url: str = self.configs.data_url
        self.user_agent: str = self.configs.user_agent
        self.timeout: int = self.configs.timeout
        self.download_status: bool = bool(self.configs.download_status)

        # Output paths
        self.external_filepath = Path(self.configs.external_path)
        self.raw_dir = Path(self.configs.raw_dir)
        self.interim_dir = Path(self.configs.interim_dir)

    def download_data(self) -> Path:
        """Download the source ZIP archive if missing or forced by config.

        Raises:
            AppException: If the HTTP request or file write fails.

        Returns:
            Path to the downloaded (or cached) external ZIP archive.
        """
        try:
            if not self.external_filepath.exists() or self.download_status:
                create_directories([self.external_filepath.parent])
                headers = {
                    "User-Agent": self.user_agent,
                    "accept-language": "en-US",
                }

                logger.info("Downloading dataset from {}", self.data_url)
                with httpx.stream(
                    "GET",
                    self.data_url,
                    headers=headers,
                    timeout=self.timeout,
                    follow_redirects=True,
                ) as response:
                    response.raise_for_status()
                    with self.external_filepath.open("wb") as file:
                        for chunk in response.iter_bytes():
                            file.write(chunk)
                logger.success(
                    "Dataset downloaded successfully: {}", self.external_filepath
                )
            else:
                logger.info(
                    "Archive already exists at {}. Skipping download.",
                    self.external_filepath,
                )
            return self.external_filepath
        except AppException:
            raise
        except Exception as e:
            err = AppException("Dataset download failed", original=e)
            err.log()
            raise err from e

    def save_dataset(self) -> list[Path]:
        """Unzip the raw Excel workbook and stream each worksheet into a CSV file.

        Raises:
            AppException: If no `.xlsx` file is found or CSV export fails.

        Returns:
            List of paths to the exported interim CSV files.
        """
        try:
            create_directories([self.raw_dir, self.interim_dir])

            logger.info("Unzipping archive: {}", self.external_filepath)
            unzipped_files = unzip_file(
                zipfile_path=self.external_filepath, unzip_dir=self.raw_dir
            )
            excel_files = [f for f in unzipped_files if f.lower().endswith(".xlsx")]
            if not excel_files:
                raise FileNotFoundError(
                    f"No .xlsx workbook found in {self.raw_dir} after extraction."
                )

            excel_filepath = self.raw_dir / excel_files[0]
            logger.info("Loading Excel workbook: {}", excel_filepath)
            workbook = load_workbook(excel_filepath, read_only=True)
            saved_csvs: list[Path] = []
            try:
                for sheet_name in workbook.sheetnames:
                    csv_stem = re.sub(r"[\s-]+", "_", sheet_name.strip().lower())
                    csv_filepath = self.interim_dir / f"{csv_stem}.csv"

                    logger.info(
                        "Exporting worksheet '{}' -> {}", sheet_name, csv_filepath
                    )
                    worksheet = workbook[sheet_name]
                    with csv_filepath.open("w", newline="", encoding="utf-8") as cf:
                        writer = csv.writer(cf)
                        for row in worksheet.iter_rows(values_only=True):
                            writer.writerow(row)

                    saved_csvs.append(csv_filepath)
                    logger.success(
                        "Saved worksheet '{}' to {}", sheet_name, csv_filepath
                    )
            finally:
                workbook.close()

            return saved_csvs
        except AppException:
            raise
        except Exception as e:
            err = AppException("Failed to extract and save dataset", original=e)
            err.log()
            raise err from e
