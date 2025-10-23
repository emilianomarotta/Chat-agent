from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams
from core.config import settings

client = QdrantClient(
    url=settings.qdrant_host
)
client.recreate_collection(
    collection_name=settings.qdrant_collection,
    vectors_config=VectorParams(size=settings.qdrant_vector_size, distance=settings.qdrant_distance),
)
print(f"Collection '{settings.qdrant_collection}' created.")