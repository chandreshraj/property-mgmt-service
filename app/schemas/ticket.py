from datetime import datetime
from typing import List
from uuid import UUID

from pydantic import BaseModel, Field


class TicketImageCreate(BaseModel):
    filename: str
    content_type: str
    data: str


class TicketImageRead(BaseModel):
    image_url: str
    created_at: datetime

    class Config:
        from_attributes = True


class TicketCreate(BaseModel):
    tenant_id: UUID
    title: str = Field(..., max_length=255)
    description: str = Field(..., max_length=2000)
    images: list[TicketImageCreate] = []


class TicketStatusUpdate(BaseModel):
    status: str = Field(..., max_length=50)
    changed_by: str = Field(..., max_length=150)


class TicketRead(BaseModel):
    id: UUID
    tenant_id: UUID
    title: str
    description: str
    category: str | None
    priority: str | None
    status: str
    vendor_id: UUID | None
    created_at: datetime
    updated_at: datetime
    closed_at: datetime | None
    images: List[TicketImageRead] = []

    class Config:
        from_attributes = True


class TicketListResponse(BaseModel):
    items: List[TicketRead]
    next_cursor: UUID | None
