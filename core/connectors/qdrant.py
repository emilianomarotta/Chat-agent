import logging
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams
from models.qdrant import QdrantVector, QdrantQueryResult

logging.basicConfig(level=logging.INFO)

class QdrantManager:
    """Manager class for interacting with Qdrant's database."""

    def __init__(
        self,
        host: str,
        api_key: str,
        collection_name: str = "chat-agent",
        dimension: int = 1024,
        distance: str = "Cosine",
    ):
        self.logger = logging.getLogger(__name__)
        self.collection_name = collection_name
        self.dimension = dimension
        self.distance = distance

        self.client = QdrantClient(url=host, api_key=api_key)
        self.logger.info(f"Connecting to Qdrant collection '{self.collection_name}'.")

        if not self.client.get_collection(self.collection_name):
            self.client.recreate_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=dimension, distance=distance),
            )
            self.logger.info(
                f"Created collection '{self.collection_name}' with dimension {dimension} and distance {distance}."
            )

    def insert_embeddings(self, vectors: list[QdrantVector]):
        """Insert embeddings with metadata into the Qdrant collection."""
        points = [
            PointStruct(id=vec.id, vector=vec.vector, payload=vec.metadata)
            for vec in vectors
        ]
        self.client.upsert(collection_name=self.collection_name, points=points)
        self.logger.info(f"Inserted {len(points)} embeddings into '{self.collection_name}'.")

    def query_embeddings(
        self, query_vector: list[float], top_k: int = 5
    ) -> list[QdrantQueryResult]:
        """Query the Qdrant collection with an embedding"""

        result = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=top_k,
            with_vectors=True,
        )
        return [
            QdrantQueryResult(
                id=point.id,
                score=point.score,
                vector=point.vector,
                metadata=point.payload,
            )
            for point in result
        ]

    def delete_vectors(self, ids: list[str]):
        """Delete vectors by their IDs."""
        self.client.delete(collection_name=self.collection_name, points_selector={"ids": ids})
        self.logger.info(f"Deleted {len(ids)} vectors from '{self.collection_name}'.")

    def list_all_ids(self) -> list[str]:
        """List all IDs in the collection."""
        result = self.client.scroll(collection_name=self.collection_name)
        return [p.id for p in result.points]