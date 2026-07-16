import logging
import httpx
from typing import Iterable

from app.core.config import settings
from app.metrics import (
    EMBEDDING_REQUESTS_TOTAL,
    EMBEDDING_REQUEST_DURATION_SECONDS,
    EMBEDDING_REQUEST_ERRORS_TOTAL,
)

logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(self) -> None:
        self.base_url = settings.ollama_host
        self.model_name = settings.ollama_embedding_model

    async def embed_text(self, text: str) -> list[float]:
        with EMBEDDING_REQUEST_DURATION_SECONDS.labels(model=self.model_name, mode="async").time():
            EMBEDDING_REQUESTS_TOTAL.labels(model=self.model_name, mode="async", status="started").inc()
            try:
                async with httpx.AsyncClient(timeout=60) as client:
                    response = await client.post(
                        f"{self.base_url}/api/embed",
                        json={"model": self.model_name, "input": text},
                    )
                    response.raise_for_status()
                    result = response.json()
                    if embedding := result.get("embedding"):
                        output = embedding
                    elif embeddings := result.get("embeddings"):
                        output = embeddings[0] if isinstance(embeddings, list) and embeddings else []
                    else:
                        data = result.get("data")
                        if isinstance(data, list) and data and isinstance(data[0], dict):
                            output = data[0].get("embedding", []) or []
                        else:
                            output = []
                    EMBEDDING_REQUESTS_TOTAL.labels(model=self.model_name, mode="async", status="success").inc()
                    return output
            except Exception:
                EMBEDDING_REQUEST_ERRORS_TOTAL.labels(model=self.model_name, mode="async").inc()
                logger.exception("Embedding async request failed for model %s", self.model_name)
                raise

    async def embed_texts(self, texts: Iterable[str]) -> list[list[float]]:
        return [await self.embed_text(text) for text in texts]

    def embed_text_sync(self, text: str) -> list[float]:
        with EMBEDDING_REQUEST_DURATION_SECONDS.labels(model=self.model_name, mode="sync").time():
            EMBEDDING_REQUESTS_TOTAL.labels(model=self.model_name, mode="sync", status="started").inc()
            try:
                with httpx.Client(timeout=60) as client:
                    response = client.post(
                        f"{self.base_url}/api/embed",
                        json={"model": self.model_name, "input": text},
                    )
                    response.raise_for_status()
                    result = response.json()
                    if embedding := result.get("embedding"):
                        output = embedding
                    elif embeddings := result.get("embeddings"):
                        output = embeddings[0] if isinstance(embeddings, list) and embeddings else []
                    else:
                        data = result.get("data")
                        if isinstance(data, list) and data and isinstance(data[0], dict):
                            output = data[0].get("embedding", []) or []
                        else:
                            output = []
                    EMBEDDING_REQUESTS_TOTAL.labels(model=self.model_name, mode="sync", status="success").inc()
                    return output
            except Exception:
                EMBEDDING_REQUEST_ERRORS_TOTAL.labels(model=self.model_name, mode="sync").inc()
                logger.exception("Embedding sync request failed for model %s", self.model_name)
                raise
