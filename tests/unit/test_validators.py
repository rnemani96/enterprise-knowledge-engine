from src.ingestion.validators import DocumentValidator
import pytest
import logging
logger = logging.getLogger(__name__)

def test_DocumentValidator():
        validator  =DocumentValidator()
        result = validator.validate_extension("HR_Policy.pdf")
        assert result is True

def test_invalid_file_extension():
    validator = DocumentValidator()
    with pytest.raises(ValueError):
        validator.validate_extension("HR_Policy.exe")

def test_valid_file_size(tmp_path):
    validator = DocumentValidator()
    file_path = tmp_path / "HR_Policy.pdf"
    file_path.write_bytes(b"x" * 1024)
    result = validator.validate_file_size(file_path)
    assert result is True

