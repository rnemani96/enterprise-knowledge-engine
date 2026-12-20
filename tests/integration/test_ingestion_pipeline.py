
import pytest
from pathlib import Path

from src.database.session import SessionLocal
from src.database.repository import DocumentRepository
from src.ingestion.ingestion_service import IngestionService


PROJECT_ROOT = Path(__file__).resolve().parents[2]
HR_PDF = PROJECT_ROOT / "data" / "raw" / "HR" / "onboarding-checklist.pdf"


@pytest.mark.integration
def test_ingest_real_pdf():
    assert HR_PDF.exists(), f"Test PDF not found: {HR_PDF}"

    db = SessionLocal()
    saved_document = None

    try:
        service = IngestionService(db)

        result = service.ingest_document(
            file_path=HR_PDF,
            department="HR",
            uploaded_by="integration_test",
        )

        metadata = result["metadata"]
        content = result["document"]
        saved_document = result["saved_document"]

        # Verify metadata
        assert metadata.file_name == HR_PDF.name
        assert metadata.file_hash
        assert metadata.department == "HR"
        assert metadata.document_id is not None

        # Verify extracted PDF content
        assert len(content) > 0
        assert all(item.content.strip() for item in content)

        # Verify database persistence
        repository = DocumentRepository(db)
        retrieved = repository.get_by_id(saved_document.document_id)

        assert retrieved is not None
        assert retrieved.file_name == HR_PDF.name
        assert retrieved.file_hash == metadata.file_hash
        assert retrieved.department == "HR"

    finally:
        if saved_document is not None:
            repository = DocumentRepository(db)
            repository.delete_document(saved_document.document_id)

        db.close()
