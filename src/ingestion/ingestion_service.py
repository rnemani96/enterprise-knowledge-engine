"""The Ingestion Service acts as the coordinator. It calls these components in the correct sequence."""
from pathlib import Path

from src.ingestion.document_loader import DocumentLoader
from src.ingestion.metadata_extractor import MetadataExtractor
from src.ingestion.validators import DocumentValidator
import logging

logger = logging.getLogger(__name__)

class IngestionService:
    def __init__(self):
        self.document_loader = DocumentLoader()
        self.document_validator = DocumentValidator()
        self.metadata_extractor = MetadataExtractor()

    def ingest_document(self, file_path,department,uploaded_by):

        self.document_validator.validate_file_exists(file_path)
        self.document_validator.validate_extension(file_path)
        file_type = Path(file_path).suffix.lower()
        self.document_validator.validate_file_size(file_path)
        document =[]

        if file_type == ".txt":
                document = self.document_loader.load_txt(file_path)
        elif file_type == ".csv":
                document = self.document_loader.load_csv(file_path)
        elif file_type == ".pdf":
                document = self.document_loader.load_pdf(file_path)
        elif file_type == ".docx":
                document = self.document_loader.load_docx(file_path)
        else:
                logger.error("Invalid file type")
                raise ValueError("Invalid file format")

        metadata = self.metadata_extractor.extract_metadata(file_path,department,uploaded_by)

        return{ "metadata":metadata ,"document":document}






