from qdrant_client import QdrantClient
import logging
from qdrant_client import QdrantClient, models
from qdrant_client.conversions.common_types import VectorParams


logger = logging.getLogger(__name__)


class QdrantRepository:
    def __init__(self):
        logger.info("QdrantRepository init")
        self.client = QdrantClient("./qdrant_data")

    def create_collection(self, collection_name):
        logger.info("QdrantRepository create_collection started")
        try:
            if self.client.collection_exists(collection_name=collection_name):
                logger.info("QdrantRepository create_collection already exists")
                return None
            collection = self.client.create_collection(collection_name=collection_name,
                                                   vectors_config=VectorParams(size=384,distance= models.Distance.COSINE))
            logger.info("QdrantRepository create_collection created")
            return collection
        except Exception as e:
            logger.error(f"Failed to create collection {collection_name}")
            logger.exception(e)
            raise




