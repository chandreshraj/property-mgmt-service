from typing import List, Optional
from uuid import UUID

from sqlalchemy import asc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.ticket import Ticket
from app.models.ticket_image import TicketImage
from app.models.ticket_history import TicketHistory


class TicketRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, ticket: Ticket) -> Ticket:
        self.session.add(ticket)
        await self.session.commit()
        await self.session.refresh(ticket)
        return ticket

    async def get_by_id(self, ticket_id: UUID) -> Optional[Ticket]:
        result = await self.session.execute(
            select(Ticket).options(selectinload(Ticket.images)).where(Ticket.id == ticket_id)
        )
        ticket = result.scalars().first()
        if ticket is not None:
            # Ensure images are loaded while the session is still open
            _ = ticket.images
        return ticket

    async def update(self, ticket: Ticket) -> Ticket:
        self.session.add(ticket)
        await self.session.commit()
        await self.session.refresh(ticket)
        return ticket

    async def list(self, limit: int, cursor: UUID | None = None, tenant_id: str | None = None) -> List[Ticket]:
        statement = select(Ticket).options(selectinload(Ticket.images)).order_by(asc(Ticket.id)).limit(limit)
        if tenant_id:
            statement = statement.where(Ticket.tenant_id == tenant_id)
        if cursor:
            statement = statement.where(Ticket.id > cursor)
        result = await self.session.execute(statement)
        return result.scalars().all()

    async def list_all(self) -> List[Ticket]:
        statement = select(Ticket).options(selectinload(Ticket.images)).order_by(asc(Ticket.id))
        result = await self.session.execute(statement)
        return result.scalars().all()

    async def add_history(self, history: TicketHistory) -> TicketHistory:
        self.session.add(history)
        await self.session.commit()
        await self.session.refresh(history)
        return history

    async def add_images(self, images: List[TicketImage]) -> None:
        self.session.add_all(images)
        await self.session.commit()
