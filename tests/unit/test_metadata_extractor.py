import re
from datetime import timezone
from pathlib import Path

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
    assert metadata.file_name == "leave_policy.pdf"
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

def test_calculate_file_hash(tmp_path):
    file_path = tmp_path / "document.txt"
    file_path.write_text("HR employee policy", encoding="utf-8")
    extractor = MetadataExtractor()
    file_hash = extractor.calculate_file_hash(file_path)
    assert len(file_hash) == 64
    assert re.fullmatch(r"[a-f0-9]{64}", file_hash)


def test_identical_files_have_same_hash(tmp_path):
    file1 = tmp_path / "document1.txt"
    file2 = tmp_path / "document2.txt"
    file1.write_text("HR employee policy", encoding="utf-8")
    file2.write_text("HR employee policy", encoding="utf-8")
    extractor = MetadataExtractor()
    assert extractor.calculate_file_hash(file1) == extractor.calculate_file_hash(file2)


def test_different_files_have_different_hashes(tmp_path):
    file1 = tmp_path / "document1.txt"
    file2 = tmp_path / "document2.txt"
    file1.write_text("HR employee policy", encoding="utf-8")
    file2.write_text("Finance department policy", encoding="utf-8")
    extractor = MetadataExtractor()
    assert extractor.calculate_file_hash(file1) != extractor.calculate_file_hash(file2)
