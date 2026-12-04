"""
summary
"""

from src.exceptions import AppException
from src.logger import logger
from src.pipelines.stage_01_data_ingestion import DataIngestionPipeline
from src.pipelines.stage_03_data_preprocessor import DataPreprocessorPipeline

STAGE_NAME = "Data Ingestion stage"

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

STAGE_NAME = "Data Preprocessor Stage"

try:
    logger.info(">>>>>> {} started <<<<<<", STAGE_NAME)
    obj = DataPreprocessorPipeline()
    obj.main()
    logger.success(">>>>>> {} completed <<<<<<\n\nx==========x", STAGE_NAME)
except AppException:
    raise
except Exception as e:
    err = AppException(f"{STAGE_NAME} failed", original=e)
    err.log()
    raise err from e
