from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class TenantCreate(BaseModel):
    name: str = Field(..., max_length=150)
    email: EmailStr
    phone: str | None = Field(None, max_length=25)
    property_address: str | None = Field(None, max_length=300)


class TenantRead(BaseModel):
    id: UUID
    name: str
    email: EmailStr
    phone: str | None
    property_address: str | None
    created_at: datetime

    class Config:
        from_attributes = True
