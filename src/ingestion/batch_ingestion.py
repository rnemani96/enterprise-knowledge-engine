
import logging
from pathlib import Path
from collections import defaultdict

from src.database.session import SessionLocal
from src.ingestion.ingestion_service import IngestionService

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def run_batch_ingestion():
    pdf_files = sorted(RAW_DATA_DIR.rglob("*.pdf"))

    summary = {
        "total_discovered": len(pdf_files),
        "successfully_ingested": 0,
        "duplicates_skipped": 0,
        "failed": 0,
        "department_wise": defaultdict(
            lambda: {"success": 0, "duplicates": 0, "failed": 0}
        ),
    }

    db = SessionLocal()

    try:
        service = IngestionService(db)

        for file_path in pdf_files:
            department = file_path.parent.name

            try:
                result = service.ingest_document(
                    file_path=file_path,
                    department=department,
                    uploaded_by="batch_ingestion",
                )

                summary["successfully_ingested"] += 1
                summary["department_wise"][department]["success"] += 1

                logger.info(
                    "Successfully ingested: %s | Document ID: %s",
                    file_path.name,
                    result["metadata"].document_id,
                )

            except ValueError as exc:
                if "already exists" in str(exc).lower():
                    summary["duplicates_skipped"] += 1
                    summary["department_wise"][department]["duplicates"] += 1
                    logger.warning("Duplicate skipped: %s", file_path.name)
                else:
                    summary["failed"] += 1
                    summary["department_wise"][department]["failed"] += 1
                    logger.exception("Validation failed: %s", file_path.name)

            except Exception:
                summary["failed"] += 1
                summary["department_wise"][department]["failed"] += 1
                logger.exception("Ingestion failed: %s", file_path.name)

    finally:
        db.close()

    summary["department_wise"] = dict(summary["department_wise"])

    return summary
