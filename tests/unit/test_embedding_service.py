import pytest
import numpy as np
from unittest.mock import patch

from src.embeddings.embedding_service import EmbeddingService


@pytest.fixture
def embedding_service():
    with patch(
        "src.embeddings.embedding_service.SentenceTransformer"
    ) as mock_model:

        def mock_encode(texts, **kwargs):
            if isinstance(texts, str):
                return np.array([0.1] * 384)

            return np.array([
                [0.1] * 384,
                [0.2] * 384
            ])

        mock_model.return_value.encode.side_effect = mock_encode

        service = EmbeddingService()
        yield service


def test_generate_embedding(embedding_service):
    embedding = embedding_service.generate_embedding("What is AI?")

    assert isinstance(embedding, list)
    assert len(embedding) == 384


def test_generate_embeddings(embedding_service):
    embeddings = embedding_service.generate_embeddings(
        ["What is AI?", "What is ML?"]
    )

    assert isinstance(embeddings, list)
    assert len(embeddings) == 2
    assert all(len(embedding) == 384 for embedding in embeddings)


def test_generate_embedding_empty_text(embedding_service):
    with pytest.raises(ValueError):
        embedding_service.generate_embedding("")


def test_generate_embedding_whitespace(embedding_service):
    with pytest.raises(ValueError):
        embedding_service.generate_embedding("   ")


def test_generate_embeddings_empty_list(embedding_service):
    with pytest.raises(ValueError):
        embedding_service.generate_embeddings([])


def test_generate_embeddings_empty_text(embedding_service):
    with pytest.raises(ValueError):
        embedding_service.generate_embeddings(["What is AI?", "   "])


def test_validate_embedding_dimension_valid(embedding_service):
    embeddings = [[0.1] * 384, [0.2] * 384]

    assert embedding_service.validate_embedding_dimension(embeddings) is True


def test_validate_embedding_dimension_invalid(embedding_service):
    with pytest.raises(ValueError):
        embedding_service.validate_embedding_dimension([[0.1] * 383])


def test_validate_embedding_dimension_none(embedding_service):
    with pytest.raises(ValueError):
        embedding_service.validate_embedding_dimension(None)


def test_validate_embedding_dimension_empty(embedding_service):
    with pytest.raises(ValueError):
        embedding_service.validate_embedding_dimension([])