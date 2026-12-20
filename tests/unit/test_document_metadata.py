
from src.ingestion.models import DocumentMetadata


def test_valid_document_metadata():
    document = DocumentMetadata(
        file_name="HR_Policy.pdf",
        file_type=".pdf",
        document_id="550e8400-e29b-41d4-a716-446655440000",
        department="HR",
        version=1,
        uploaded_by="Rajesh",
        upload_timestamp="2026-12-14T10:00:00",
        file_hash="a" * 64
    )

    assert document.file_name == "HR_Policy.pdf"
    assert document.version == 1
    assert len(document.file_hash) == 64
