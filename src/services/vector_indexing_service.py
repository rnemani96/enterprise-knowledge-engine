from src.vectorstore.qdrant_repository import QdrantRepository
from src.embeddings.embedding_service import EmbeddingService
import logging

logger=logging.getLogger(__name__)

class VectorIndexingService():
    def __init__(self):
        logger.info("VectorIndexingService initialized")
        self.qdrant_repository = QdrantRepository()
        self.embedding_service = EmbeddingService()

    def index_chunks(self,collection_name, chunks):
        try:
            if chunks is None or len(chunks) == 0:
                raise ValueError("The chunks should not be empty or none")

            chunk_contents = []
            for chunk in chunks:
                chunk_contents.append(chunk.content)

            generated_embeddings = self.embedding_service.generate_embeddings(chunk_contents)
            logger.info("Generated embeddings")
            self.embedding_service.validate_embedding_dimension(generated_embeddings)
            logger.info("validated embeddings")
            self.qdrant_repository.store_embeddings(collection_name, generated_embeddings, chunks)
            logger.info("stored embeddings")
            logger.info("completed indexing")
        except Exception as e:
            logger.exception("failed indexing: {}".format(e))
            raise





