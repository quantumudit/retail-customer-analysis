"""Entry point for running the end-to-end retail customer ETL pipeline."""

from typing import Protocol

from rca.core.pipelines.stage_01_data_ingestion import DataIngestionPipeline
from rca.core.pipelines.stage_02_data_validation import DataValidationPipeline
from rca.core.pipelines.stage_03_data_preprocessor import DataPreprocessorPipeline
from rca.shared.exceptions import AppException
from rca.shared.logger import logger


class PipelineStage(Protocol):
    """Protocol implemented by each pipeline stage runner."""

    def main(self) -> None: ...


def run_stage(stage_name: str, pipeline: PipelineStage) -> None:
    """Execute a single ETL pipeline stage with structured logging."""
    try:
        logger.info(">>>>>> {} started <<<<<<", stage_name)
        pipeline.main()
        logger.success(">>>>>> {} completed <<<<<<\n\nx==========x", stage_name)
    except AppException:
        raise
    except Exception as e:
        err = AppException(f"{stage_name} failed", original=e)
        err.log()
        raise err from e


def main() -> None:
    """Run Ingestion -> Validation -> Preprocessing in sequence."""
    stages: list[tuple[str, PipelineStage]] = [
        ("Data Ingestion Stage", DataIngestionPipeline()),
        ("Data Validation Stage", DataValidationPipeline()),
        ("Data Preprocessor Stage", DataPreprocessorPipeline()),
    ]
    for stage_name, pipeline in stages:
        run_stage(stage_name, pipeline)


if __name__ == "__main__":
    main()
