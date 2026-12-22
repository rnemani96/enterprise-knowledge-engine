from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(self):
        logger.info("Initializing Embedding Service")
        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2"
        )
        logger.info("Loaded Embedding Model successfully")

    def generate_embedding(self, text: str):
        try:
            if text is None or not text.strip():
                raise ValueError("Input text cannot be None or empty")

            logger.info("Generating embedding")
            embedding = self.model.encode(text.strip()).tolist()
            logger.info("Embedding generated successfully")
            return embedding

        except Exception:
            logger.exception("Embedding generation failed")
            raise

    def generate_embeddings(self, texts: list[str]):
        try:
            if not texts:
                raise ValueError("Input texts cannot be empty")

            for text in texts:
                if text is None or not text.strip():
                    raise ValueError("Input text cannot be None or empty")

            logger.info("Generating batch embeddings")
            embeddings = self.model.encode(
                [text.strip() for text in texts]
            ).tolist()

            logger.info("Batch embeddings generated successfully")
            return embeddings

        except Exception:
            logger.exception("Batch embedding generation failed")
            raise

    def validate_embedding_dimension(self, embeddings):
        logger.info("Validating embedding dimensions")

        if embeddings is None or len(embeddings) == 0:
            raise ValueError("Embeddings cannot be None or empty")

        for embedding in embeddings:
            if embedding is None or len(embedding) != 384:
                raise ValueError("Each embedding must contain exactly 384 values")

        logger.info("All embedding dimensions validated successfully")
        return True