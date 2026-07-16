import asyncio
import logging
from celery import Celery

from app.core.config import settings
from app.database.session import async_session
from app.models.ticket import Ticket, TicketStatus
from app.repositories.ticket_repository import TicketRepository
from app.repositories.tenant_repository import TenantRepository
from app.services.llm_service import LLMService
from app.services.embedding_service import EmbeddingService
from app.services.duplicate_service import DuplicateService
from app.services.vendor_service import VendorService
from app.vector.qdrant_client import QdrantService
from app.workers.notification_worker import send_notification

logger = logging.getLogger(__name__)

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
    logger.info("Starting AI ticket processing for %s", ticket_id)
    llm_service = LLMService()
    embedding_service = EmbeddingService()
    qdrant_service = QdrantService()
    async with async_session() as session:
        repository = TicketRepository(session)
        tenant_repository = TenantRepository(session)
        vendor_service = VendorService(session)
        ticket = await repository.get_by_id(ticket_id)
        if not ticket:
            logger.warning("Ticket %s not found during AI processing", ticket_id)
            return {"status": "ticket_not_found"}

        tenant = await tenant_repository.get_by_id(ticket.tenant_id)
        if not tenant:
            logger.warning("Tenant %s not found for ticket %s", ticket.tenant_id, ticket_id)

        try:
            analysis = llm_service.classify_ticket_sync(description)
            logger.info("LLM analysis completed for %s: %s", ticket_id, analysis)
        except Exception:
            logger.exception("LLM analysis failed for ticket %s", ticket_id)
            ticket.status = TicketStatus.OPEN
            await repository.update(ticket)
            return {"status": "llm_failure"}

        _apply_analysis(ticket, analysis)
        await repository.update(ticket)

        try:
            embedding = embedding_service.embed_text_sync(description)
            logger.info("Embedding generated for %s, length=%s", ticket_id, len(embedding))
        except Exception:
            logger.exception("Embedding generation failed for ticket %s", ticket_id)
            return {"status": "embedding_failure"}

        try:
            qdrant_service.upload_vectors([
                {
                    "id": ticket_id,
                    "vector": embedding,
                    "payload": {"ticket_id": ticket_id, "description": description},
                }
            ])
            logger.info("Uploaded embedding for ticket %s to Qdrant", ticket_id)
        except Exception:
            logger.exception("Qdrant upload failed for ticket %s", ticket_id)
            return {"status": "qdrant_upload_failure"}

        duplicate_service = DuplicateService(qdrant_service, llm_service)
        duplicate_id = await duplicate_service.detect_duplicate(ticket_id, description, embedding)
        logger.info("Duplicate detection completed for %s, duplicate_id=%s", ticket_id, duplicate_id)
        if duplicate_id:
            ticket.status = TicketStatus.WAITING_FOR_PARTS
            await repository.update(ticket)

        available_vendor = await vendor_service.find_available_vendor(ticket.category)
        if available_vendor:
            ticket.vendor_id = available_vendor.id
            ticket.status = TicketStatus.ASSIGNED
            await repository.update(ticket)
            await vendor_service.assign_vendor(available_vendor)

            send_notification.delay(
                "vendor_assigned",
                {
                    "ticket_id": ticket_id,
                    "vendor_name": available_vendor.name,
                    "vendor_email": available_vendor.email,
                    "tenant_email": tenant.email if tenant else None,
                },
            )
        else:
            logger.info("No available vendor found for ticket %s", ticket_id)

        logger.info("Ticket AI processing finished for %s", ticket_id)
        return {"status": "processed", "duplicate_ticket_id": duplicate_id}


@celery_app.task(name="app.workers.ticket_ai_worker.process_ticket_ai")
def process_ticket_ai(ticket_id: str, description: str) -> dict[str, str]:
    return asyncio.run(_process_ticket_ai(ticket_id, description))
