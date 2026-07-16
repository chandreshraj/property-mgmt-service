import uuid
from sqlalchemy import Column, Float, String

from app.database.base import Base


class Vendor(Base):
    __tablename__ = "vendor"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(200), nullable=False)
    email = Column(String(255), nullable=True)
    category = Column(String(100), nullable=False)
    service_area = Column(String(200), nullable=True)
    rating = Column(Float, nullable=True)
    availability_status = Column(String(50), nullable=False, default="AVAILABLE")
