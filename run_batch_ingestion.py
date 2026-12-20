from src.ingestion.batch_ingestion import run_batch_ingestion

import logging

logger= logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
batch_ingestion_runner = run_batch_ingestion()
logger.info(batch_ingestion_runner)