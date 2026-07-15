import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, String

from app.database.base import Base


class Tenant(Base):
    __tablename__ = "tenant"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(150), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    phone = Column(String(25), nullable=True)
    property_address = Column(String(300), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
