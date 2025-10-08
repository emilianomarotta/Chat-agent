from uuid import uuid4
import numpy as np

from core.config import settings
from models.qdrant import QdrantVector
from core.connectors.qdrant import QdrantManager

DIM = 768 

manager = QdrantManager(
    host=settings.qdrant_host,
    api_key=settings.qdrant_api_key,
)

texts = [
    "Hola mundo",
    "Este es un texto de prueba",
    "Qdrant embeddings",
    "Prueba de vectores",
    "Otro texto cualquiera"
]

vectors = [
    QdrantVector(
        id=str(uuid4()),
        vector=np.random.rand(DIM).tolist(),
        metadata={"text": txt}
    )
    for i, txt in enumerate(texts)
]

#manager.insert_embeddings(vectors)
#print(f"Inserted {len(vectors)} vectors using QdrantManager.")

top_k = 3

query_vector = np.random.rand(DIM).tolist()
results = manager.query_embeddings(query_vector=query_vector, top_k=top_k)
print(f"Top {top_k} results:")
for res in results:
    print(f"ID: {res.id}, Score: {res.score}, Metadata: {res.metadata}")
