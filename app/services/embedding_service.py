import httpx
from typing import Iterable

from app.core.config import settings


class EmbeddingService:
    def __init__(self) -> None:
        self.base_url = settings.ollama_host
        self.model_name = settings.ollama_embedding_model

    async def embed_text(self, text: str) -> list[float]:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{self.base_url}/api/embed",
                json={"model": self.model_name, "input": text},
            )
            response.raise_for_status()
            result = response.json()
            if embedding := result.get("embedding"):
                return embedding
            if embeddings := result.get("embeddings"):
                return embeddings[0] if isinstance(embeddings, list) and embeddings else []
            data = result.get("data")
            if isinstance(data, list) and data and isinstance(data[0], dict):
                return data[0].get("embedding", []) or []
            return []

    async def embed_texts(self, texts: Iterable[str]) -> list[list[float]]:
        return [await self.embed_text(text) for text in texts]

    def embed_text_sync(self, text: str) -> list[float]:
        with httpx.Client(timeout=60) as client:
            response = client.post(
                f"{self.base_url}/api/embed",
                json={"model": self.model_name, "input": text},
            )
            response.raise_for_status()
            result = response.json()
            if embedding := result.get("embedding"):
                return embedding
            if embeddings := result.get("embeddings"):
                return embeddings[0] if isinstance(embeddings, list) and embeddings else []
            data = result.get("data")
            if isinstance(data, list) and data and isinstance(data[0], dict):
                return data[0].get("embedding", []) or []
            return []
