"""The Ingestion Service acts as the coordinator. It calls these components in the correct sequence."""
from pathlib import Path

from src.database.repository import DocumentRepository
from src.ingestion.document_loader import DocumentLoader
from src.ingestion.metadata_extractor import MetadataExtractor
from src.ingestion.validators import DocumentValidator
from src.ingestion.chunker import DocumentChunker
from src.services.vector_indexing_service import VectorIndexingService
import logging

logger = logging.getLogger(__name__)

class IngestionService:
    def __init__(self,db):
        self.document_loader = DocumentLoader()
        self.document_validator = DocumentValidator()
        self.metadata_extractor = MetadataExtractor()
        self.document_repository =DocumentRepository(db)
        self.document_chunker = DocumentChunker()
        self.vector_indexing_service = VectorIndexingService()

    def ingest_document(self, file_path,department,uploaded_by):



        self.document_validator.validate_file_exists(file_path)
        self.document_validator.validate_extension(file_path)
        file_type = Path(file_path).suffix.lower()
        self.document_validator.validate_file_size(file_path)

        # metadata extraction
        metadata = self.metadata_extractor.extract_metadata(file_path, department, uploaded_by)

        #duplicate detection
        existing_document=self.document_repository.get_by_hash(metadata.file_hash,department)
        if existing_document:
            raise ValueError("Document already exists")

        #content extraction
        document = []
        if file_type == ".txt":
                document = self.document_loader.load_txt(file_path)
        elif file_type == ".csv":
                document = self.document_loader.load_csv(file_path)
        elif file_type == ".pdf":
                document = self.document_loader.load_pdf(file_path)
        elif file_type == ".docx":
                document = self.document_loader.load_docx(file_path)

        #integrate PostgreSQL persistence
        metadata_dict = metadata.model_dump()
        chunks = self.document_chunker.split_documents(document)
        saved_document = self.document_repository.create_document(metadata_dict)
        saved_chunks = self.document_repository.create_chunks(saved_document.document_id,chunks)
        self.vector_indexing_service.index_chunks("enterprise_documents" ,saved_chunks)

        return{ "metadata":metadata ,"document":document,"saved_document":saved_document,"chunks":chunks,"saved_chunks":saved_chunks,"vector_indexed": True }






