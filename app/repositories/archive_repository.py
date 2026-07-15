from datetime import datetime
from typing import Iterable

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket
from app.models.ticket_archive import TicketArchive


class ArchiveRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def archive_tickets(self, tickets: Iterable[Ticket]) -> None:
        archived = []
        for ticket in tickets:
            archived.append(
                TicketArchive(
                    id=ticket.id,
                    tenant_id=ticket.tenant_id,
                    title=ticket.title,
                    description=ticket.description,
                    category=ticket.category,
                    priority=ticket.priority,
                    status=ticket.status,
                    vendor_id=ticket.vendor_id,
                    created_at=ticket.created_at,
                    updated_at=ticket.updated_at,
                    closed_at=ticket.closed_at,
                )
            )
        self.session.add_all(archived)
        await self.session.commit()

    async def delete_tickets(self, tickets: Iterable[Ticket]) -> None:
        for ticket in tickets:
            await self.session.delete(ticket)
        await self.session.commit()
