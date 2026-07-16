import logging
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.http import models as rest

from app.core.config import settings
from app.metrics import (
    QDRANT_UPLOAD_REQUESTS_TOTAL,
    QDRANT_UPLOAD_DURATION_SECONDS,
    QDRANT_SEARCH_REQUESTS_TOTAL,
    QDRANT_SEARCH_DURATION_SECONDS,
)

logger = logging.getLogger(__name__)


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
        collection = settings.qdrant_collection
        with QDRANT_UPLOAD_DURATION_SECONDS.labels(collection=collection).time():
            QDRANT_UPLOAD_REQUESTS_TOTAL.labels(collection=collection).inc()
            try:
                self.client.upsert(collection_name=collection, points=points)
            except Exception:
                logger.exception("Failed to upload vectors to Qdrant collection %s", collection)
                raise

    def search_vectors(self, vector: list[float], limit: int = 5) -> list[rest.ScoredPoint]:
        collection = settings.qdrant_collection
        with QDRANT_SEARCH_DURATION_SECONDS.labels(collection=collection).time():
            QDRANT_SEARCH_REQUESTS_TOTAL.labels(collection=collection).inc()
            try:
                result = self.client.query_points(
                    collection_name=collection,
                    query=vector,
                    limit=limit,
                    with_payload=False,
                )
                return result.points
            except Exception:
                logger.exception("Failed to search vectors in Qdrant collection %s", collection)
                raise
