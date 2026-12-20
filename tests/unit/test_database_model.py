
from src.database.base import Base
from src.database.models import Document


def test_document_model_registration():
    assert "documents" in Base.metadata.tables


def test_document_columns():
    columns = Document.__table__.columns

    expected_columns = {
        "document_id",
        "file_name",
        "file_type",
        "department",
        "version",
        "uploaded_by",
        "upload_timestamp",
        "file_hash",
    }

    assert set(columns.keys()) == expected_columns


def test_document_constraints():
    constraints = Document.__table__.constraints

    assert any(
        constraint.name == "uq_department_file_hash"
        for constraint in constraints
    )

    indexes = Document.__table__.indexes

    assert any(
        index.name == "ix_documents_file_hash"
        for index in indexes
    )
