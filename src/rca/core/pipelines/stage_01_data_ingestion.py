"""Stage 01 pipeline: downloads and extracts raw retail data into interim CSVs."""

from rca.core.components.data_ingestion import DataIngestion
from rca.shared.exceptions import AppException
from rca.shared.logger import logger


class DataIngestionPipeline:
    """Orchestrates Stage 01 data download and worksheet extraction."""

    def main(self) -> None:
        """Execute data download and Excel-to-CSV extraction."""
        try:
            logger.info("Data ingestion started")
            data_ingestion = DataIngestion()
            data_ingestion.download_data()
            data_ingestion.save_dataset()
            logger.success("Data ingestion completed successfully")
        except AppException:
            raise
        except Exception as excp:
            err = AppException("Data ingestion pipeline failed", original=excp)
            err.log()
            raise err from excp


if __name__ == "__main__":
    STAGE_NAME = "Data Ingestion Stage"

    try:
        logger.info(">>>>>> {} started <<<<<<", STAGE_NAME)
        DataIngestionPipeline().main()
        logger.success(">>>>>> {} completed <<<<<<\n\nx==========x", STAGE_NAME)
    except AppException:
        raise
    except Exception as e:
        err = AppException(f"{STAGE_NAME} failed", original=e)
        err.log()
        raise err from e
