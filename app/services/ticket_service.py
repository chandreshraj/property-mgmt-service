import base64
import logging
from datetime import datetime
from typing import List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket, TicketStatus
from app.models.ticket_history import TicketHistory
from app.models.ticket_image import TicketImage
from app.repositories.ticket_repository import TicketRepository
from app.repositories.tenant_repository import TenantRepository
from app.services.llm_service import LLMService
from app.services.embedding_service import EmbeddingService
from app.services.duplicate_service import DuplicateService
from app.services.notification_service import NotificationService
from app.services.vendor_service import VendorService
from app.storage.minio_client import MinIOClient
from app.vector.qdrant_client import QdrantService

logger = logging.getLogger(__name__)


class TicketService:
    def __init__(
        self,
        session: AsyncSession,
        llm_service: LLMService,
        embedding_service: EmbeddingService,
        qdrant_service: QdrantService,
    ) -> None:
        self.repository = TicketRepository(session)
        self.tenant_repository = TenantRepository(session)
        self.vendor_service = VendorService(session)
        self.notification_service = NotificationService()
        self.llm_service = llm_service
        self.embedding_service = embedding_service
        self.qdrant_service = qdrant_service
        self.minio_client = MinIOClient()
        self.duplicate_service = DuplicateService(qdrant_service, llm_service)

    async def create_ticket(self, tenant_id: UUID, title: str, description: str, images: List[dict[str, str]]) -> Ticket:
        # Extract descriptions from images using LLM
        image_descriptions = []
        for image in images:
            try:
                extracted_desc = await self.llm_service.extract_image_description(
                    image.data,
                    image.filename
                )
                if extracted_desc:
                    image_descriptions.append(extracted_desc)
            except Exception as e:
                logger.warning(f"Failed to extract image description: {e}")
                continue

        # Combine original description with extracted image descriptions
        combined_description = description
        if image_descriptions:
            combined_description += "\n\n--- Image Analysis ---\n" + "\n".join(
                [f"• {desc}" for desc in image_descriptions]
            )

        ticket = Ticket(tenant_id=str(tenant_id), title=title, description=combined_description, status=TicketStatus.OPEN)
        await self.repository.create(ticket)

        for image in images:
            raw_image = base64.b64decode(image.data)
            object_name = f"tickets/{ticket.id}/{image.filename}"
            upload_url = self.minio_client.upload_file(object_name, raw_image, image.content_type)
            ticket_image = TicketImage(ticket_id=ticket.id, image_url=upload_url)
            await self.repository.add_images([ticket_image])

        tenant = await self.tenant_repository.get_by_id(tenant_id)
        if tenant and tenant.email:
            from app.workers.notification_worker import send_notification

            send_notification.delay(
                "ticket_created",
                {
                    "ticket_id": str(ticket.id),
                    "tenant_email": tenant.email,
                },
            )

        from app.workers.ticket_ai_worker import process_ticket_ai
        process_ticket_ai.delay(str(ticket.id), ticket.description)

        ticket = await self.repository.get_by_id(ticket.id)
        return ticket

    async def get_ticket(self, ticket_id: UUID) -> Ticket | None:
        return await self.repository.get_by_id(ticket_id)

    async def update_status(self, ticket_id: UUID, status: str, changed_by: str) -> Ticket | None:
        ticket = await self.repository.get_by_id(ticket_id)
        if not ticket:
            return None
        old_status = ticket.status
        ticket.status = status
        if status == TicketStatus.CLOSED:
            ticket.closed_at = datetime.utcnow()
        ticket.updated_at = datetime.utcnow()
        await self.repository.update(ticket)
        history = TicketHistory(ticket_id=ticket.id, old_status=old_status, new_status=status, changed_by=changed_by)
        await self.repository.add_history(history)
        return ticket

    async def list_tickets(
        self, limit: int = 50, cursor: UUID | None = None, tenant_id: str | None = None
    ) -> tuple[List[Ticket], UUID | None]:
        limit = min(limit, 100)
        items = await self.repository.list(limit + 1, cursor, tenant_id)
        next_cursor = None
        if len(items) > limit:
            next_cursor = items[-1].id
            items = items[:-1]
        return items, next_cursor

    async def list_all_tickets(self) -> List[Ticket]:
        return await self.repository.list_all()

    async def _process_ai(self, ticket: Ticket) -> None:
        analysis = await self.llm_service.classify_ticket(ticket.description)
        ticket.category = analysis.get("category", "OTHER")
        ticket.priority = analysis.get("priority", "MEDIUM")
        await self.repository.update(ticket)
        embedding = await self.embedding_service.embed_text(ticket.description)
        self.qdrant_service.upload_vectors([
            {
                "id": str(ticket.id),
                "vector": embedding,
                "payload": {"ticket_id": str(ticket.id), "description": ticket.description},
            }
        ])
        duplicate_id = await self.duplicate_service.detect_duplicate(str(ticket.id), ticket.description, embedding)
        if duplicate_id:
            ticket.status = TicketStatus.WAITING_FOR_PARTS
            await self.repository.update(ticket)
