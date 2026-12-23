
import pytest
import pymupdf

from src.database.session import SessionLocal
from src.database.repository import DocumentRepository
from src.ingestion.ingestion_service import IngestionService


@pytest.mark.integration
def test_ingest_real_pdf(tmp_path):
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

        # Initialize Qdrant collection using the service's client
        service.vector_indexing_service.qdrant_repository.create_collection(
            "enterprise_documents"
        )

        result = service.ingest_document(
            file_path=pdf_path,
            department="HR",
            uploaded_by="integration_test",
        )

        metadata = result["metadata"]
        content = result["document"]
        chunks = result["chunks"]
        saved_document = result["saved_document"]
        saved_chunks = result["saved_chunks"]

        repository = DocumentRepository(db)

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

        # Verify chunk metadata
        for chunk in chunks:
            assert chunk.source == pdf_path.name
            assert chunk.page_number is not None

        # Verify saved chunks
        assert saved_chunks
        assert len(saved_chunks) == len(chunks)

        for index, chunk in enumerate(saved_chunks):
            assert chunk.document_id == saved_document.document_id
            assert chunk.chunk_index == index
            assert chunk.content.strip()

        # Verify vector indexing status
        assert result["vector_indexed"] is True

        # Verify document persistence
        retrieved = repository.get_by_id(saved_document.document_id)

        assert retrieved is not None
        assert retrieved.file_name == pdf_path.name
        assert retrieved.file_hash == metadata.file_hash
        assert retrieved.department == "HR"

        # Verify chunk retrieval from PostgreSQL
        retrieved_chunks = repository.get_chunks_by_document_id(
            saved_document.document_id
        )

        assert len(retrieved_chunks) == len(chunks)

        indexes = [chunk.chunk_index for chunk in retrieved_chunks]
        assert indexes == list(range(len(chunks)))

        for original, retrieved_chunk in zip(chunks, retrieved_chunks):
            assert original.content == retrieved_chunk.content
            assert retrieved_chunk.document_id == saved_document.document_id

    finally:
        if saved_document is not None:
            repository = DocumentRepository(db)
            repository.delete_document(saved_document.document_id)

        db.close()
