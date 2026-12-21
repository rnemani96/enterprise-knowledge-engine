
import pytest
import pymupdf

from pathlib import Path

from src.database.session import SessionLocal
from src.database.repository import DocumentRepository
from src.ingestion.ingestion_service import IngestionService


@pytest.mark.integration
def test_ingest_real_pdf(tmp_path):
    # Create a unique temporary PDF
    pdf_path = tmp_path / "integration_test.pdf"

    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text(
        (72, 72),
        "Integration testing document. Employee onboarding policy."
    )
    pdf.save(pdf_path)
    pdf.close()

    db = SessionLocal()
    saved_document = None

    try:
        service = IngestionService(db)

        result = service.ingest_document(
            file_path=pdf_path,
            department="HR",
            uploaded_by="integration_test",
        )

        metadata = result["metadata"]
        content = result["document"]
        chunks = result["chunks"]
        saved_document = result["saved_document"]

        # Verify metadata
        assert metadata.file_name == pdf_path.name
        assert metadata.file_hash
        assert metadata.department == "HR"
        assert metadata.document_id is not None

        # Verify extracted content
        assert content
        assert all(item.content.strip() for item in content)

        # Verify chunk generation
        assert chunks
        assert all(chunk.content.strip() for chunk in chunks)

        # Verify metadata preservation
        for chunk in chunks:
            assert chunk.source == pdf_path.name
            assert chunk.page_number is not None

        # Verify PostgreSQL persistence
        repository = DocumentRepository(db)
        retrieved = repository.get_by_id(saved_document.document_id)

        assert retrieved is not None
        assert retrieved.file_name == pdf_path.name
        assert retrieved.file_hash == metadata.file_hash
        assert retrieved.department == "HR"

    finally:
        if saved_document is not None:
            repository = DocumentRepository(db)
            repository.delete_document(saved_document.document_id)

        db.close()
