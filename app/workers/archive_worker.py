from datetime import datetime, timedelta

from celery import Celery
from sqlalchemy import select

from app.core.config import settings
from app.database.session import async_session
from app.models.ticket import Ticket, TicketStatus
from app.repositories.archive_repository import ArchiveRepository

celery_app = Celery(
    "archive_worker",
    broker=settings.redis_url,
    backend=settings.redis_url,
)
celery_app.conf.task_routes = {"app.workers.archive_worker.archive_old_tickets": {"queue": "archive"}}


@celery_app.task(name="app.workers.archive_worker.archive_old_tickets")
async def archive_old_tickets() -> dict[str, int]:
    async with async_session() as session:
        cutoff = datetime.utcnow() - timedelta(days=365)
        statement = select(Ticket).where(Ticket.status == TicketStatus.CLOSED, Ticket.closed_at < cutoff)
        result = await session.execute(statement)
        tickets = result.scalars().all()
        if not tickets:
            return {"archived": 0}
        repository = ArchiveRepository(session)
        await repository.archive_tickets(tickets)
        await repository.delete_tickets(tickets)
        return {"archived": len(tickets)}
