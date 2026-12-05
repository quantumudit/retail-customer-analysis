"""Stage 03 pipeline: cleans interim CSVs into processed and final datasets."""

from rca.core.components.data_preprocessor import DataPreprocessor
from rca.shared.exceptions import AppException
from rca.shared.logger import logger


class DataPreprocessorPipeline:
    """Orchestrates Stage 03 consolidation, cleaning, and feature derivation."""

    def main(self) -> None:
        """Execute transaction cleaning and export processed/final CSVs."""
        try:
            logger.info("Data preprocessing started")
            preprocessor = DataPreprocessor()
            preprocessor.save_processed_data()
            logger.success("Data preprocessing completed successfully")
        except AppException:
            raise
        except Exception as excp:
            err = AppException("Data preprocessing pipeline failed", original=excp)
            err.log()
            raise err from excp


if __name__ == "__main__":
    STAGE_NAME = "Data Preprocessor Stage"

    try:
        logger.info(">>>>>> {} started <<<<<<", STAGE_NAME)
        DataPreprocessorPipeline().main()
        logger.success(">>>>>> {} completed <<<<<<\n\nx==========x", STAGE_NAME)
    except AppException:
        raise
    except Exception as e:
        err = AppException(f"{STAGE_NAME} failed", original=e)
        err.log()
        raise err from e
