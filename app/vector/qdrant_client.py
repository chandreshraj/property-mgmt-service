from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.http import models as rest

from app.core.config import settings


class QdrantService:
    def __init__(self) -> None:
        self.client = QdrantClient(url=settings.qdrant_host)
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        if settings.qdrant_collection not in self.client.get_collections().collections:
            self.client.recreate_collection(
                collection_name=settings.qdrant_collection,
                vectors_config=rest.VectorParams(size=768, distance=rest.Distance.COSINE),
            )

    def upload_vectors(self, points: list[rest.PointStruct]) -> None:
        self.client.upsert(collection_name=settings.qdrant_collection, points=points)

    def search_vectors(self, vector: list[float], limit: int = 5) -> list[rest.ScoredPoint]:
        result = self.client.query_points(
            collection_name=settings.qdrant_collection,
            query=vector,
            limit=limit,
            with_payload=False,
        )
        return result.points
