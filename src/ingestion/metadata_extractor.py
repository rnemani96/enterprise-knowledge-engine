"""Path — extracts filename and extension.
uuid — generates a unique document ID.
datetime and timezone — generate the UTC upload timestamp.
A UUID identifies an upload instance. A SHA-256 hash identifies the file's content.
This lets us identify duplicate content even when filenames differ"""

import logging
import hashlib
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
from src.ingestion.models import DocumentMetadata

logger = logging.getLogger(__name__)
class MetadataExtractor:

    def extract_metadata(self,file_path,department,uploaded_by):
        logger.info(f"extracting metadata from {file_path}")
        file_name = Path(file_path).name
        file_type = Path(file_path).suffix.lower()
        document_id= str(uuid4())
        version = 1
        upload_timestamp = datetime.now(timezone.utc)
        file_hash = self.calculate_file_hash(file_path)

        document_metadata = DocumentMetadata(
            file_name = file_name,
            file_type = file_type,
            document_id = document_id,
            department = department,
            version = version,
            uploaded_by = uploaded_by,
            upload_timestamp =upload_timestamp,
            file_hash = file_hash

        )
        logger.info(f"completed extracting metadata from {file_path}")
        return document_metadata

    def calculate_file_hash(self,file_path):
        sha256_hash = hashlib.sha256()
        with open(file_path, 'rb') as f:
            #Reads 8 KB at a time
            for chunk in iter(lambda: f.read(8192), b""):
                sha256_hash.update(chunk)

        return sha256_hash.hexdigest()


