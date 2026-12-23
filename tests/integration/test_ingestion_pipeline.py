
import pytest
import pymupdf

from qdrant_client import models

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
    service = None

    try:
        service = IngestionService(db)

        qdrant_repository = (
            service.vector_indexing_service.qdrant_repository
        )
        qdrant_client = qdrant_repository.client

        collection_name = "enterprise_documents"

        # Initialize Qdrant collection
        qdrant_repository.create_collection(collection_name)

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

        # Verify PostgreSQL chunk persistence
        assert saved_chunks
        assert len(saved_chunks) == len(chunks)

        for index, chunk in enumerate(saved_chunks):
            assert chunk.document_id == saved_document.document_id
            assert chunk.chunk_index == index
            assert chunk.content.strip()

        # Verify vector indexing status
        assert result["vector_indexed"] is True

        # Verify Qdrant collection
        assert qdrant_client.collection_exists(
            collection_name=collection_name
        )

        # Filter vectors belonging to this document
        document_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(
                        value=str(saved_document.document_id)
                    ),
                )
            ]
        )

        # Verify stored vector count
        vector_count = qdrant_client.count(
            collection_name=collection_name,
            count_filter=document_filter,
            exact=True,
        )

        assert vector_count.count == len(saved_chunks)

        # Retrieve stored vectors and payloads
        points, next_page_offset = qdrant_client.scroll(
            collection_name=collection_name,
            scroll_filter=document_filter,
            limit=len(saved_chunks),
            with_payload=True,
            with_vectors=False,
        )

        assert len(points) == len(saved_chunks)

        # Verify each vector's payload
        stored_contents = []

        for point in points:
            assert point.payload is not None
            assert point.payload["document_id"] == str(
                saved_document.document_id
            )
            assert point.payload["chunk_id"]
            assert point.payload["content"].strip()

            stored_contents.append(point.payload["content"])

        expected_contents = [chunk.content for chunk in saved_chunks]

        assert sorted(stored_contents) == sorted(expected_contents)

        # Verify document persistence
        retrieved = repository.get_by_id(
            saved_document.document_id
        )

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

        for original, retrieved_chunk in zip(
            chunks, retrieved_chunks
        ):
            assert original.content == retrieved_chunk.content
            assert (
                retrieved_chunk.document_id
                == saved_document.document_id
            )

    finally:
        if saved_document is not None:
            repository = DocumentRepository(db)

            # Remove test vectors from Qdrant
            if service is not None:
                service.vector_indexing_service.qdrant_repository.client.delete(
                    collection_name="enterprise_documents",
                    points_selector=models.FilterSelector(
                        filter=models.Filter(
                            must=[
                                models.FieldCondition(
                                    key="document_id",
                                    match=models.MatchValue(
                                        value=str(
                                            saved_document.document_id
                                        )
                                    ),
                                )
                            ]
                        )
                    ),
                )

            # Remove test document and chunks from PostgreSQL
            repository.delete_document(saved_document.document_id)

        db.close()
