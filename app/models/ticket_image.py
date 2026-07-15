import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship

from app.database.base import Base


class TicketImage(Base):
    __tablename__ = "ticket_image"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    ticket_id = Column(String(36), ForeignKey("ticket.id", ondelete="CASCADE"), nullable=False)
    image_url = Column(String(1000), nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    ticket = relationship("Ticket", back_populates="images")
