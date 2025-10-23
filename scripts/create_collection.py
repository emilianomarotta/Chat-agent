from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams
from core.config import settings

client = QdrantClient(
    url=settings.qdrant_host
)
client.recreate_collection(
    collection_name="chat-agent",
    vectors_config=VectorParams(size=1024, distance="Cosine"),
)
print("Collection 'chat-agent' created.")