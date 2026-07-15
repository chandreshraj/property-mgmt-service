from typing import Any
from uuid import UUID

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.ticket import Ticket
from app.vector.qdrant_client import QdrantService
from app.services.embedding_service import EmbeddingService


class SearchService:
    def __init__(self, session: AsyncSession, qdrant_service: QdrantService, embedding_service: EmbeddingService) -> None:
        self.session = session
        self.qdrant_service = qdrant_service
        self.embedding_service = embedding_service

    async def structured_search(
        self,
        category: str | None = None,
        status: str | None = None,
        ticket_id: UUID | None = None,
    ) -> list[Ticket]:
        statement = select(Ticket).options(selectinload(Ticket.images))
        criteria = []
        if ticket_id:
            criteria.append(Ticket.id == ticket_id)
        if category:
            criteria.append(Ticket.category == category)
        if status:
            criteria.append(Ticket.status == status)
        if criteria:
            statement = statement.where(and_(*criteria))
        result = await self.session.execute(statement)
        return result.scalars().all()

    async def semantic_search(self, query: str, limit: int = 10) -> list[UUID]:
        embedding = await self.embedding_service.embed_text(query)
        results = self.qdrant_service.search_vectors(embedding, limit)
        return [UUID(str(point.id)) for point in results if point.id]
