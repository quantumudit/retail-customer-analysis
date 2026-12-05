"""Stage 02 pipeline: validates interim CSV schemas before preprocessing."""

from rca.core.components.data_validation import DataValidation
from rca.shared.exceptions import AppException
from rca.shared.logger import logger


class DataValidationPipeline:
    """Orchestrates Stage 02 schema and dtype validation on interim CSVs."""

    def main(self) -> None:
        """Execute schema validation across all interim CSV files."""
        try:
            logger.info("Data validation started")
            validator = DataValidation()
            validator.validate_all_files()
            logger.success("Data validation completed successfully")
        except AppException:
            raise
        except Exception as excp:
            err = AppException("Data validation pipeline failed", original=excp)
            err.log()
            raise err from excp


if __name__ == "__main__":
    STAGE_NAME = "Data Validation Stage"

    try:
        logger.info(">>>>>> {} started <<<<<<", STAGE_NAME)
        DataValidationPipeline().main()
        logger.success(">>>>>> {} completed <<<<<<\n\nx==========x", STAGE_NAME)
    except AppException:
        raise
    except Exception as e:
        err = AppException(f"{STAGE_NAME} failed", original=e)
        err.log()
        raise err from e
