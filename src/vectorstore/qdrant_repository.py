
import logging
from qdrant_client import QdrantClient, models


logger = logging.getLogger(__name__)


class QdrantRepository:
    def __init__(self):
        logger.info("QdrantRepository init")
        self.client = QdrantClient(path="./qdrant_data")

    def create_collection(self, collection_name):
        logger.info("QdrantRepository create_collection started")
        try:
            if self.client.collection_exists(collection_name=collection_name):
                logger.info("QdrantRepository create_collection already exists")
                return None
            collection = self.client.create_collection(collection_name=collection_name,
                                                   vectors_config=models.VectorParams(size=384,distance= models.Distance.COSINE))
            logger.info("QdrantRepository create_collection created")
            return collection
        except Exception as e:
            logger.error(f"Failed to create collection {collection_name}")
            logger.exception(e)
            raise
    def store_embeddings(self,collection_name,embeddings,chunks):
        logger.info("QdrantRepository store_embeddings started")
        try:
            if self.client.collection_exists(collection_name=collection_name):
                    if not embeddings or not chunks:
                        raise ValueError("Embeddings and chunks cannot be empty")

                    if len(embeddings) != len(chunks):
                        raise ValueError("Embeddings and chunks count must match")
                    points = []
                    for chunk, embedding in zip(chunks, embeddings):
                        if len(embedding) != 384:
                            raise ValueError("Embedding length must be 384")
                        points.append(
                            models.PointStruct(
                                id=str(chunk.chunk_id),
                                vector=embedding,
                                payload={
                                    "document_id": str(chunk.document_id),
                                    "chunk_id": str(chunk.chunk_id),
                                    "content": chunk.content,
                                    "page_number": chunk.page_number,
                                    "row_number": chunk.row_number,
                                }
                            )
                        )

                    self.client.upsert(
                        collection_name=collection_name,
                        points=points
                    )
                    logger.info(f"Successfully stored {len(points)} embeddings in {collection_name}")
            else:
                logger.error("Collection does not exists")
                raise ValueError(f"Collection '{collection_name}' does not exist")

        except Exception as e:
            logger.error(f"Failed to store_embeddings {collection_name}")
            logger.exception(e)
            raise






