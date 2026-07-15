from typing import Optional

from app.services.llm_service import LLMService
from app.vector.qdrant_client import QdrantService


class DuplicateService:
    def __init__(self, qdrant_service: QdrantService, llm_service: LLMService) -> None:
        self.qdrant_service = qdrant_service
        self.llm_service = llm_service

    async def detect_duplicate(self, ticket_id: str, description: str, vector: list[float]) -> Optional[str]:
        candidates = self.qdrant_service.search_vectors(vector, limit=5)
        for candidate in candidates:
            if candidate.id == ticket_id:
                continue
            if candidate.score is None or candidate.score < 0.9:
                continue
            candidate_description = candidate.payload.get("description", "") if getattr(candidate, "payload", None) else ""
            result = await self.llm_service.compare_duplicate(description, candidate_description)
            if result.get("same_issue"):
                return result.get("duplicate_ticket_id", str(candidate.id))
        return None
