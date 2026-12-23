
import pytest
from unittest.mock import patch
from types import SimpleNamespace
from uuid import uuid4

from src.services.vector_indexing_service import VectorIndexingService


@pytest.fixture
def service():
    with patch("src.services.vector_indexing_service.QdrantRepository"), \
         patch("src.services.vector_indexing_service.EmbeddingService"):

        instance = VectorIndexingService()
        yield instance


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


def test_service_initialization(service):
    assert service.embedding_service is not None
    assert service.qdrant_repository is not None


def test_index_chunks_success(service, sample_chunks, sample_embeddings):
    service.embedding_service.generate_embeddings.return_value = sample_embeddings

    result = service.index_chunks("test_collection", sample_chunks)

    service.embedding_service.generate_embeddings.assert_called_once_with(
        [chunk.content for chunk in sample_chunks]
    )

    service.embedding_service.validate_embedding_dimension.assert_called_once_with(
        sample_embeddings
    )

    service.qdrant_repository.store_embeddings.assert_called_once_with(
        "test_collection",
        sample_embeddings,
        sample_chunks
    )

    assert result is None


def test_index_chunks_empty_list(service):
    with pytest.raises(ValueError, match="chunks should not be empty"):
        service.index_chunks("test_collection", [])


def test_index_chunks_none(service):
    with pytest.raises(ValueError, match="chunks should not be empty"):
        service.index_chunks("test_collection", None)


def test_embedding_generation_failure(service, sample_chunks):
    service.embedding_service.generate_embeddings.side_effect = RuntimeError(
        "Embedding generation failed"
    )

    with pytest.raises(RuntimeError, match="Embedding generation failed"):
        service.index_chunks("test_collection", sample_chunks)


def test_dimension_validation_failure(service, sample_chunks, sample_embeddings):
    service.embedding_service.generate_embeddings.return_value = sample_embeddings
    service.embedding_service.validate_embedding_dimension.side_effect = ValueError(
        "Invalid embedding dimension"
    )

    with pytest.raises(ValueError, match="Invalid embedding dimension"):
        service.index_chunks("test_collection", sample_chunks)


def test_qdrant_storage_failure(service, sample_chunks, sample_embeddings):
    service.embedding_service.generate_embeddings.return_value = sample_embeddings
    service.qdrant_repository.store_embeddings.side_effect = RuntimeError(
        "Qdrant storage failed"
    )

    with pytest.raises(RuntimeError, match="Qdrant storage failed"):
        service.index_chunks("test_collection", sample_chunks)
