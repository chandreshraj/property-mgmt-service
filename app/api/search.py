from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.database.session import get_session
from app.models.ticket import Ticket
from app.schemas.ticket import TicketRead
from app.services.embedding_service import EmbeddingService
from app.services.search_service import SearchService
from app.vector.qdrant_client import QdrantService
from sqlalchemy import select
from sqlalchemy.orm import selectinload

router = APIRouter()


@router.get("/", response_model=List[TicketRead])
async def search_tickets(
    q: Optional[str] = Query(None, min_length=1),
    category: Optional[str] = None,
    status: Optional[str] = None,
    ticket_id: Optional[UUID] = Query(None, alias="ticketid"),
    session: AsyncSession = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    if ticket_id:
        result = await session.execute(
            select(Ticket).options(selectinload(Ticket.images)).where(Ticket.id == ticket_id)
        )
        ticket = result.scalar_one_or_none()
        return [ticket] if ticket else []

    search_service = SearchService(session, QdrantService(), EmbeddingService())
    structured = await search_service.structured_search(category, status)
    semantic_ids = []
    if q:
        semantic_ids = await search_service.semantic_search(q)
    combined = {str(item.id): item for item in structured}
    if semantic_ids:
        result = await session.execute(
            select(Ticket).options(selectinload(Ticket.images)).where(Ticket.id.in_(semantic_ids))
        )
        for item in result.scalars().all():
            combined[str(item.id)] = item
    return list(combined.values())
