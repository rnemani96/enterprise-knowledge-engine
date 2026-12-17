"""Path — extracts filename and extension.
uuid — generates a unique document ID.
datetime and timezone — generate the UTC upload timestamp."""

import logging
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
from src.ingestion.models import DocumentMetadata

logger = logging.getLogger(__name__)
class MetadataExtractor:

    def extract_metadata(self,file_path,department,uploaded_by):
        logger.info(f"extracting metadata from {file_path}")
        filename = Path(file_path).name
        file_type = Path(file_path).suffix.lower()
        document_id= str(uuid4())
        version = 1
        upload_timestamp = datetime.now(timezone.utc)

        document_metadata = DocumentMetadata(
            filename = filename,
            file_type = file_type,
            document_id = document_id,
            department = department,
            version = version,
            uploaded_by = uploaded_by,
            upload_timestamp =upload_timestamp
        )
        logger.info(f"completed extracting metadata from {file_path}")
        return document_metadata

