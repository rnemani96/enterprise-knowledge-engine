import pytest
from unittest.mock import patch, MagicMock
from types import SimpleNamespace
from uuid import uuid4

from src.vectorstore.qdrant_repository import QdrantRepository


@pytest.fixture
def repository():
    with patch("src.vectorstore.qdrant_repository.QdrantClient") as mock_client:
        mock_client.return_value.collection_exists.return_value = True

        repo = QdrantRepository()
        repo.client = mock_client.return_value

        yield repo


@pytest.fixture
def sample_chunks():
    return [
        SimpleNamespace(
            chunk_id=uuid4(),
            document_id=uuid4(),
            content="What is artificial intelligence?",
            page_number=1,
            row_number=None
        ),
        SimpleNamespace(
            chunk_id=uuid4(),
            document_id=uuid4(),
            content="What is machine learning?",
            page_number=2,
            row_number=None
        )
    ]


@pytest.fixture
def sample_embeddings():
    return [
        [0.1] * 384,
        [0.2] * 384
    ]


def test_repository_initialization(repository):
    assert repository.client is not None


def test_create_collection(repository):
    repository.client.collection_exists.return_value = False

    repository.create_collection("test_collection")

    repository.client.create_collection.assert_called_once()


def test_create_existing_collection(repository):
    repository.client.collection_exists.return_value = True

    result = repository.create_collection("test_collection")

    assert result is None
    repository.client.create_collection.assert_not_called()


def test_store_embeddings(repository, sample_embeddings, sample_chunks):
    repository.store_embeddings(
        "test_collection",
        sample_embeddings,
        sample_chunks
    )

    repository.client.upsert.assert_called_once()

    call_args = repository.client.upsert.call_args
    points = call_args.kwargs["points"]

    assert len(points) == 2
    assert points[0].id == str(sample_chunks[0].chunk_id)
    assert points[0].vector == sample_embeddings[0]
    assert points[0].payload["content"] == sample_chunks[0].content


def test_store_empty_embeddings(repository, sample_chunks):
    with pytest.raises(ValueError):
        repository.store_embeddings("test_collection", [], sample_chunks)

    repository.client.upsert.assert_not_called()


def test_store_empty_chunks(repository, sample_embeddings):
    with pytest.raises(ValueError):
        repository.store_embeddings("test_collection", sample_embeddings, [])

    repository.client.upsert.assert_not_called()


def test_store_mismatched_counts(repository, sample_chunks):
    embeddings = [[0.1] * 384]

    with pytest.raises(ValueError):
        repository.store_embeddings(
            "test_collection",
            embeddings,
            sample_chunks
        )

    repository.client.upsert.assert_not_called()


def test_store_missing_collection(repository, sample_embeddings, sample_chunks):
    repository.client.collection_exists.return_value = False

    with pytest.raises(ValueError, match="does not exist"):
        repository.store_embeddings(
            "test_collection",
            sample_embeddings,
            sample_chunks
        )

    repository.client.upsert.assert_not_called()


def test_store_invalid_embedding_dimension(repository, sample_chunks):
    embeddings = [
        [0.1] * 383,
        [0.2] * 384
    ]

    with pytest.raises(ValueError, match="Embedding length must be 384"):
        repository.store_embeddings(
            "test_collection",
            embeddings,
            sample_chunks
        )

    repository.client.upsert.assert_not_called()