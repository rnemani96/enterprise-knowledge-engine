
import pytest

from src.ingestion.chunker import DocumentChunker
from src.ingestion.models import DocumentContent


@pytest.fixture
def chunker():
    return DocumentChunker()


def test_short_text(chunker):
    document = DocumentContent(
        content="This is a short document.",
        source="test.pdf",
        page_number=1,
        row_number=None
    )

    result = chunker.split_documents([document])

    assert len(result) == 1
    assert result[0].content == document.content


def test_long_text(chunker):
    document = DocumentContent(
        content="This is a test sentence. " * 100,
        source="test.pdf",
        page_number=1,
        row_number=None
    )

    result = chunker.split_documents([document])

    assert len(result) > 1
    assert all(len(chunk.content) <= 800 for chunk in result)


def test_chunk_overlap(chunker):
    document = DocumentContent(
        content="This is a test sentence. " * 100,
        source="test.pdf",
        page_number=1,
        row_number=None
    )

    result = chunker.split_documents([document])

    assert len(result) > 1
    overlap = result[0].content[-120:]
    assert overlap.strip() in result[1].content


def test_empty_text(chunker):
    document = DocumentContent(
        content="   \n  ",
        source="empty.pdf",
        page_number=1,
        row_number=None
    )

    result = chunker.split_documents([document])

    assert result == []


def test_metadata_preservation(chunker):
    document = DocumentContent(
        content="Employee leave policy details.",
        source="hr_policy.pdf",
        page_number=3,
        row_number=None
    )

    result = chunker.split_documents([document])

    assert result[0].source == "hr_policy.pdf"
    assert result[0].page_number == 3
    assert result[0].row_number is None


def test_multiple_documents(chunker):
    documents = [
        DocumentContent(
            content="First document.",
            source="first.pdf",
            page_number=1,
            row_number=None
        ),
        DocumentContent(
            content="Second document.",
            source="second.pdf",
            page_number=2,
            row_number=None
        )
    ]

    result = chunker.split_documents(documents)

    assert len(result) == 2
    assert result[0].source == "first.pdf"
    assert result[1].source == "second.pdf"
