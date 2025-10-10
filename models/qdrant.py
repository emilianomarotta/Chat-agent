from typing import List, Dict, Any, Optional

from pydantic import BaseModel

class QdrantVector(BaseModel):
    id: str
    vector: List[float]
    metadata: Dict[str, Any]

class QdrantQueryResult(BaseModel):
    id: str
    score: float
    vector: List[float]
    metadata: Optional[Dict[str, Any]] = None
