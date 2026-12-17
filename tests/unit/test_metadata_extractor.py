from datetime import timezone

from src.ingestion.metadata_extractor import MetadataExtractor
from src.ingestion.models import DocumentMetadata


def test_extract_metadata(tmp_path):
    file_path = tmp_path / "leave_policy.pdf"
    file_path.write_text("Sample document")

    extractor = MetadataExtractor()

    metadata = extractor.extract_metadata(
        file_path=file_path,
        department="HR",
        uploaded_by="admin"
    )

    assert isinstance(metadata, DocumentMetadata)
    assert metadata.filename == "leave_policy.pdf"
    assert metadata.file_type == ".pdf"
    assert metadata.department == "HR"
    assert metadata.uploaded_by == "admin"
    assert metadata.version == 1
    assert metadata.document_id is not None
    assert metadata.upload_timestamp.tzinfo == timezone.utc


def test_unique_document_ids(tmp_path):
    file_path = tmp_path / "leave_policy.pdf"
    file_path.write_text("Sample document")

    extractor = MetadataExtractor()

    metadata1 = extractor.extract_metadata(file_path, "HR", "admin")
    metadata2 = extractor.extract_metadata(file_path, "HR", "admin")

    assert metadata1.document_id != metadata2.document_id