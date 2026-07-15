import asyncio
from celery import Celery
from sqlalchemy import select

from app.core.config import settings
from app.database.session import async_session
from app.models.ticket import Ticket, TicketStatus
from app.repositories.ticket_repository import TicketRepository
from app.services.llm_service import LLMService
from app.services.embedding_service import EmbeddingService
from app.services.duplicate_service import DuplicateService
from app.services.notification_service import NotificationService
from app.vector.qdrant_client import QdrantService

celery_app = Celery(
    "ticket_ai_worker",
    broker=settings.redis_url,
    backend=settings.redis_url,
)
celery_app.conf.task_routes = {"app.workers.ticket_ai_worker.process_ticket_ai": {"queue": "ai"}}


def _apply_analysis(ticket: Ticket, analysis: dict[str, str]) -> None:
    ticket.category = analysis.get("category", "OTHER")
    ticket.priority = analysis.get("priority", "MEDIUM")
    ticket.status = TicketStatus.OPEN


async def _process_ticket_ai(ticket_id: str, description: str) -> dict[str, str]:
    llm_service = LLMService()
    embedding_service = EmbeddingService()
    qdrant_service = QdrantService()
    async with async_session() as session:
        repository = TicketRepository(session)
        ticket = await repository.get_by_id(ticket_id)
        if not ticket:
            return {"status": "ticket_not_found"}

        analysis = llm_service.classify_ticket_sync(description)
        _apply_analysis(ticket, analysis)
        await repository.update(ticket)

        embedding = embedding_service.embed_text_sync(description)
        qdrant_service.upload_vectors([
            {
                "id": ticket_id,
                "vector": embedding,
                "payload": {"ticket_id": ticket_id, "description": description},
            }
        ])

        duplicate_service = DuplicateService(qdrant_service, llm_service)
        duplicate_id = await duplicate_service.detect_duplicate(ticket_id, description, embedding)
        if duplicate_id:
            ticket.status = TicketStatus.WAITING_FOR_PARTS
            await repository.update(ticket)

        notifier = NotificationService()
        notifier.send_ticket_created(ticket_id, "tenant@service.local")

        return {"status": "processed", "duplicate_ticket_id": duplicate_id}


@celery_app.task(name="app.workers.ticket_ai_worker.process_ticket_ai")
def process_ticket_ai(ticket_id: str, description: str) -> dict[str, str]:
    return asyncio.run(_process_ticket_ai(ticket_id, description))
