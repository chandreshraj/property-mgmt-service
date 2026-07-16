from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.database.session import get_session
from app.models.tenant import Tenant
from app.models.ticket import Ticket
from app.repositories.user_repository import UserRepository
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
    tenant_id = None
    if current_user["role"] == "TENANT":
        user_repo = UserRepository(session)
        user = await user_repo.get_by_id(current_user["id"])
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        # Find tenant by email
        result = await session.execute(
            select(Tenant).where(Tenant.email == user.email)
        )
        tenant = result.scalars().first()
        if not tenant:
            return []
        tenant_id = tenant.id

    if ticket_id:
        statement = select(Ticket).options(selectinload(Ticket.images)).where(Ticket.id == ticket_id)
        if tenant_id:
            statement = statement.where(Ticket.tenant_id == tenant_id)
        result = await session.execute(statement)
        ticket = result.scalar_one_or_none()
        return [ticket] if ticket else []

    search_service = SearchService(session, QdrantService(), EmbeddingService())
    structured = await search_service.structured_search(category, status)
    if tenant_id:
        structured = [t for t in structured if str(t.tenant_id) == str(tenant_id)]

    semantic_ids = []
    if q:
        semantic_ids = await search_service.semantic_search(q)
    combined = {str(item.id): item for item in structured}
    if semantic_ids:
        statement = select(Ticket).options(selectinload(Ticket.images)).where(Ticket.id.in_(semantic_ids))
        if tenant_id:
            statement = statement.where(Ticket.tenant_id == tenant_id)
        result = await session.execute(statement)
        for item in result.scalars().all():
            combined[str(item.id)] = item
    return list(combined.values())
