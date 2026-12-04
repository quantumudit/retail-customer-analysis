"""WIP"""

from src.components.data_ingestion import DataIngestion
from src.exceptions import AppException
from src.logger import logger


class DataIngestionPipeline:
    """_summary_"""

    def __init__(self):
        pass

    def main(self):
        """_summary_

        Raises:
            CustomException: _description_
        """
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
        obj = DataIngestionPipeline()
        obj.main()
        logger.success(">>>>>> {} completed <<<<<<\n\nx==========x", STAGE_NAME)
    except AppException:
        raise
    except Exception as e:
        err = AppException(f"{STAGE_NAME} failed", original=e)
        err.log()
        raise err from e
