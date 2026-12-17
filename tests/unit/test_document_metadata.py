import pytest
from pydantic import ValidationError
from src.ingestion.models import DocumentMetadata

def test_valid_document_metadata():
    document = DocumentMetadata(
        filename="HR_Policy.pdf",
        file_type="PDF",
        document_id="DOC101",
        department="HR",
        version=1,
        uploaded_by="Rajesh",
        upload_timestamp="2026-12-14T10:00:00"
    )

    assert document.filename == "HR_Policy.pdf"
    assert document.version == 1