from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user, require_role
from app.database.session import get_session
from app.models.ticket import Ticket
from app.schemas.ticket import TicketCreate, TicketListResponse, TicketRead, TicketStatusUpdate
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.ticket_service import TicketService
from app.vector.qdrant_client import QdrantService

router = APIRouter()


@router.post("/", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    payload: TicketCreate,
    session: AsyncSession = Depends(get_session),
    current_user: dict = Depends(require_role("TENANT", "ADMIN")),
):
    service = TicketService(session, LLMService(), EmbeddingService(), QdrantService())
    ticket = await service.create_ticket(payload.tenant_id, payload.title, payload.description, payload.images)
    return TicketRead.model_validate(ticket)


@router.get("/all", response_model=List[TicketRead])
async def list_all_tickets(
    session: AsyncSession = Depends(get_session),
    current_user: dict = Depends(get_current_user),
) -> List[TicketRead]:
    service = TicketService(session, LLMService(), EmbeddingService(), QdrantService())
    items = await service.list_all_tickets()
    return items


@router.get("/{ticket_id}", response_model=TicketRead)
async def get_ticket(
    ticket_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: dict = Depends(get_current_user),
):
    service = TicketService(session, LLMService(), EmbeddingService(), QdrantService())
    ticket = await service.get_ticket(ticket_id)
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    if current_user["role"] == "TENANT" and str(ticket.tenant_id) != current_user["id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
    return ticket


@router.patch("/{ticket_id}/status", response_model=TicketRead)
async def update_ticket_status(
    ticket_id: UUID,
    payload: TicketStatusUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: dict = Depends(require_role("VENDOR", "ADMIN")),
):
    service = TicketService(session, LLMService(), EmbeddingService(), QdrantService())
    ticket = await service.update_status(ticket_id, payload.status, payload.changed_by)
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    return ticket


@router.get("/", response_model=TicketListResponse)
async def list_tickets(
    limit: int = Query(50, ge=1, le=100),
    cursor: Optional[UUID] = None,
    session: AsyncSession = Depends(get_session),
    current_user: dict = Depends(get_current_user),
) -> TicketListResponse:
    service = TicketService(session, LLMService(), EmbeddingService(), QdrantService())
    items, next_cursor = await service.list_tickets(limit, cursor)
    return TicketListResponse(items=items, next_cursor=next_cursor)


@router.get("/", response_model=TicketListResponse)
async def list_tickets(
    limit: int = Query(50, ge=1, le=100),
    cursor: Optional[UUID] = None,
    session: AsyncSession = Depends(get_session),
    current_user: dict = Depends(get_current_user),
) -> TicketListResponse:
    service = TicketService(session, LLMService(), EmbeddingService(), QdrantService())
    items, next_cursor = await service.list_tickets(limit, cursor)
    return TicketListResponse(items=items, next_cursor=next_cursor)
